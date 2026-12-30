using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Animations;
using UnityEngine.Playables;
using UnityEngine.Rendering;

namespace Kaos
{
    public struct CharacterPose
    {
        public Vector3 Velocity;
        public bool Grounded;
        public bool Crouching;
        public bool Sliding;
        public float LookPitch;
        /// <summary>Adım sayacı (her adımda 1 artar). Boşsa karakter kendisi hesaplar.</summary>
        public float? StridePhase;
    }

    /// <summary>
    /// KAOS karakteri: gerçek hareket klipleri (yürüme, koşma, eğilme, zıplama, kayma) + üstüne kodla ince ayar.
    /// Basan ayak yerde sabit kalır, gövde gidilen yöne döner, eller eşyayı kavrar.
    /// Başka karakterlerde de kullanılabilir: KaosKarakter prefab'ını koy, "Self Driven" açıkken hareketine bakıp yürür, koşar, düşer.
    /// </summary>
    [RequireComponent(typeof(Animator))]
    public class KaosCharacter : MonoBehaviour
    {
        [Serializable]
        public class Gait
        {
            public AnimationClip clip;
            [Tooltip("Klibin doğal hızı (m/sn) ve iki adımda aldığı yol (m).")]
            public float speed;
            public float cycle;
            [Tooltip("Sol ayağın yerde kaldığı aralık (döngü oranı). Sağ ayak yarım döngü sonra basar.")]
            public float plantStart = 0.04f;
            public float plantEnd = 0.2f;
        }

        const float ToeHeight = 0.025f;
        const float AnkleHeight = 0.105f;

        enum Slot { Idle, Walk, Jog, Sprint, CrouchIdle, CrouchWalk, Air, Slide, ActA, ActB, Count }

        [Tooltip("Açıkken pozu objenin hareketinden çıkarır. Oyuncuda kapalıdır.")]
        [SerializeField] bool selfDriven = true;
        [SerializeField] float runSpeed = 8.5f;
        [Tooltip("Sıradan insan duruşu: ayaklar yakın, kollar yanda, eller gevşek. Klipler dövüşçü duruşuna göredir.")]
        [SerializeField] bool relaxed;

        [Header("Klipler")]
        [SerializeField] AnimationClip idle;
        [SerializeField] Gait walk;
        [SerializeField] Gait jog;
        [SerializeField] Gait sprint;
        [SerializeField] AnimationClip crouchIdle;
        [SerializeField] Gait crouchWalk;
        [SerializeField] AnimationClip jump;
        [SerializeField] AnimationClip slideLoop;

        [Header("Görünüm")]
        [SerializeField] Renderer legs;
        [SerializeField] Renderer[] upperBody;
        [SerializeField] Transform eyes;
        [Tooltip("Gerçekçi insanlarda göz kapağı kemikleri: üst sağ, üst sol, alt sağ, alt sol.")]
        [SerializeField] Transform[] lids;

        class Foot
        {
            public Transform Upper, Lower, End;
            public Vector3 Toe;           // Parmak ucu, bileğin yerel uzayında
            public float Side;
            public Vector3 Position;      // Klipteki yeri, karakter uzayında
            public Quaternion Rotation;
            public Vector3 Locked;        // Yere bastığı dünya noktası
            public float LockedYaw;
            public Vector3 Offset;
            public float YawOffset;
            public bool Planted;
            public float Step = 1f;       // Yerinde dönerken atılan adım, 1 = bitti
        }

        class Arm
        {
            public Transform Upper, Lower, Hand;
            public Quaternion UpperRest, LowerRest, HandRest;
            public Transform[] Fingers;
            public Quaternion[] FingerParentRest, FingerRest;
            public float Side;
            public float Weight;
        }

        Animator animator;
        PlayableGraph graph;
        AnimationMixerPlayable mixer;
        readonly AnimationClipPlayable[] slots = new AnimationClipPlayable[(int)Slot.Count];
        readonly float[] weights = new float[(int)Slot.Count];
        Transform hips, spine, chest, upperChest, neck, head;
        Quaternion chestRest, thighRest, neckRest, headRest;
        Foot right, left;
        Arm rightArm, leftArm;
        HeldModel held;
        readonly List<HeldModel> stowed = new();
        readonly List<Transform> attached = new();
        Spring landing;
        Vector3 lastPosition;
        Vector3 lastVelocity;
        Vector3 lean;
        float heading;
        float legsYaw;
        float phase;
        float move;
        float crouch;
        float air;
        float slide;
        float act;
        float actBlend;
        float actTime;
        float armed;
        float stance;
        float fallSpeed;
        float climb;
        float sink;
        float squat;
        float nextBlink;
        Vector3[] lidRest;
        Vector3 headUp;
        bool backwards;
        bool actOnB;
        AnimationClip acting;
        bool firstPerson;

        /// <summary>İki adımda alınan yol. Hızlandıkça adım uzar.</summary>
        public static float CycleLength(float speed) => 0.9f + speed * 0.5f;

        /// <summary>Şu an oynayan özel hareket (oturma, dans...), yoksa null.</summary>
        public AnimationClip Acting => acting;
        public Transform RightHand => rightArm.Hand;
        /// <summary>Şu an eldeki model, yoksa null.</summary>
        public HeldModel Held => held;
        public Transform Head => head;
        /// <summary>Adım sayacı: elde sallanan eşya koşu adımına bununla uyar.</summary>
        public float StridePhase => phase;
        /// <summary>Yataydaki hızı (m/sn).</summary>
        public float MoveSpeed => lastVelocity.magnitude;

        void Awake()
        {
            animator = GetComponent<Animator>();
            animator.applyRootMotion = false;
            animator.cullingMode = AnimatorCullingMode.AlwaysAnimate;
            Transform Bone(HumanBodyBones b) => animator.GetBoneTransform(b);
            hips = Bone(HumanBodyBones.Hips);
            spine = Bone(HumanBodyBones.Spine);
            chest = Bone(HumanBodyBones.Chest);
            upperChest = Bone(HumanBodyBones.UpperChest);
            neck = Bone(HumanBodyBones.Neck);
            head = Bone(HumanBodyBones.Head);
            right = new Foot { Upper = Bone(HumanBodyBones.RightUpperLeg), Lower = Bone(HumanBodyBones.RightLowerLeg), End = Bone(HumanBodyBones.RightFoot), Side = 1f };
            left = new Foot { Upper = Bone(HumanBodyBones.LeftUpperLeg), Lower = Bone(HumanBodyBones.LeftLowerLeg), End = Bone(HumanBodyBones.LeftFoot), Side = -1f };
            rightArm = MakeArm(1f, HumanBodyBones.RightUpperArm, HumanBodyBones.RightLowerArm, HumanBodyBones.RightHand, HumanBodyBones.RightThumbProximal);
            leftArm = MakeArm(-1f, HumanBodyBones.LeftUpperArm, HumanBodyBones.LeftLowerArm, HumanBodyBones.LeftHand, HumanBodyBones.LeftThumbProximal);
            right.Toe = right.End.InverseTransformPoint(Bone(HumanBodyBones.RightToes).position);
            left.Toe = left.End.InverseTransformPoint(Bone(HumanBodyBones.LeftToes).position);
            var toRoot = Quaternion.Inverse(transform.rotation);
            chestRest = toRoot * upperChest.rotation;
            thighRest = toRoot * right.Upper.rotation;
            neckRest = toRoot * neck.rotation;
            headRest = toRoot * head.rotation;
            if (lids != null) lidRest = Array.ConvertAll(lids, l => l.localPosition);
            headUp = head.InverseTransformDirection(transform.up);
            BuildGraph();
        }

        /// <summary>Dinlenme (T) pozunu saklar: kavrama dönüşleri buna göre uygulanır.</summary>
        Arm MakeArm(float side, HumanBodyBones upper, HumanBodyBones lower, HumanBodyBones hand, HumanBodyBones thumb)
        {
            var toRoot = Quaternion.Inverse(transform.rotation);
            var arm = new Arm { Side = side, Upper = animator.GetBoneTransform(upper), Lower = animator.GetBoneTransform(lower), Hand = animator.GetBoneTransform(hand) };
            arm.UpperRest = toRoot * arm.Upper.rotation;
            arm.LowerRest = toRoot * arm.Lower.rotation;
            arm.HandRest = toRoot * arm.Hand.rotation;
            arm.Fingers = new Transform[15];
            arm.FingerParentRest = new Quaternion[15];
            arm.FingerRest = new Quaternion[15];
            for (var i = 0; i < 15; i++)
            {
                // Unity sırası baş parmakla başlar, kavrama verisi işaret parmağıyla
                var bone = animator.GetBoneTransform(thumb + (i + 3) % 15);
                arm.Fingers[i] = bone;
                arm.FingerParentRest[i] = toRoot * bone.parent.rotation;
                arm.FingerRest[i] = bone.localRotation;
            }
            return arm;
        }

        void BuildGraph()
        {
            graph = PlayableGraph.Create("KaosKarakter");
            graph.SetTimeUpdateMode(DirectorUpdateMode.Manual);
            mixer = AnimationMixerPlayable.Create(graph, (int)Slot.Count);
            AnimationPlayableOutput.Create(graph, "Govde", animator).SetSourcePlayable(mixer);
            SetClip(Slot.Idle, idle);
            SetClip(Slot.Walk, walk.clip);
            SetClip(Slot.Jog, jog.clip);
            SetClip(Slot.Sprint, sprint.clip);
            SetClip(Slot.CrouchIdle, crouchIdle);
            SetClip(Slot.CrouchWalk, crouchWalk.clip);
            SetClip(Slot.Air, jump);
            SetClip(Slot.Slide, slideLoop);
            graph.Play();
        }

        void SetClip(Slot slot, AnimationClip clip)
        {
            var i = (int)slot;
            if (slots[i].IsValid())
            {
                mixer.DisconnectInput(i);
                slots[i].Destroy();
            }
            slots[i] = AnimationClipPlayable.Create(graph, clip);
            slots[i].SetApplyFootIK(false);
            slots[i].SetSpeed(0);
            graph.Connect(slots[i], 0, mixer, i);
        }

        void OnEnable()
        {
            lastPosition = transform.position;
            right.Planted = left.Planted = false;
        }

        void OnDestroy()
        {
            if (graph.IsValid()) graph.Destroy();
        }

        void LateUpdate()
        {
            if (!selfDriven || Time.deltaTime <= 0f) return;
            var velocity = (transform.position - lastPosition) / Time.deltaTime;
            lastPosition = transform.position;
            Pose(new CharacterPose { Velocity = velocity, Grounded = Mathf.Abs(velocity.y) < 2f });
        }

        /// <summary>Kendi kameramızda gövde yalnızca gölge düşürür, bacaklar görünür kalır.</summary>
        public void SetFirstPerson(bool on)
        {
            firstPerson = on;
            foreach (var part in upperBody) part.shadowCastingMode = BodyShadow;
            if (held != null) SetShadow(held);
            foreach (var item in stowed) SetShadow(item);
            foreach (var item in attached)
                if (item != null) foreach (var part in item.GetComponentsInChildren<Renderer>()) part.shadowCastingMode = BodyShadow;
        }

        /// <summary>Kendi kameramızdan mı bakılıyor? Öyleyse üst gövde yalnızca gölge düşürür.</summary>
        public bool FirstPerson => firstPerson;

        /// <summary>Sırta takılı şeyleri başka gövdeye geçirir.</summary>
        public void MoveAttached(KaosCharacter other)
        {
            foreach (var item in attached) if (item != null) other.Attach(item, Vector3.zero, Quaternion.identity);
            attached.Clear();
        }

        /// <summary>Karakterin eline eşya modeli verir. null verince eli boşalır.</summary>
        public void Hold(HeldModel prefab)
        {
            if (held != null) Destroy(held.gameObject);
            held = prefab != null ? Instantiate(prefab, transform) : null;
            if (held != null) SetShadow(held);
        }

        /// <summary>Kaldırılmış silahları sırtta ve kalçada gösterir.</summary>
        public void Stow(IEnumerable<HeldModel> prefabs)
        {
            foreach (var item in stowed) Destroy(item.gameObject);
            stowed.Clear();
            foreach (var prefab in prefabs)
            {
                if (prefab == null) continue;
                var item = Instantiate(prefab, prefab.stowOnBack ? upperChest : right.Upper);
                var rest = Quaternion.Inverse(prefab.stowOnBack ? chestRest : thighRest);
                item.transform.localRotation = rest * Quaternion.Euler(prefab.stowRotation);
                item.transform.localPosition = rest * prefab.stowPosition;
                SetShadow(item);
                stowed.Add(item);
            }
        }

        /// <summary>Sırta takılan şey (sırt takımı, çanta). Yer ve yön, ayakta dik duran karakterin üst göğsüne göredir.</summary>
        public void Attach(Transform item, Vector3 position, Quaternion rotation)
        {
            var rest = Quaternion.Inverse(chestRest);
            item.SetParent(upperChest, false);
            item.SetLocalPositionAndRotation(rest * position, rest * rotation);
            foreach (var part in item.GetComponentsInChildren<Renderer>()) part.shadowCastingMode = BodyShadow;
            attached.RemoveAll(a => a == null);
            attached.Add(item);
        }

        void SetShadow(HeldModel item)
        {
            // Kalçadaki silah kendi bacağımızda durur, bakınca görünsün
            var visible = item != held && !item.stowOnBack;
            foreach (var part in item.GetComponentsInChildren<Renderer>()) part.shadowCastingMode = visible ? ShadowCastingMode.On : BodyShadow;
        }

        ShadowCastingMode BodyShadow => firstPerson ? ShadowCastingMode.ShadowsOnly : ShadowCastingMode.On;

        /// <summary>Tüm gövdeyle özel hareket oynatır: oturma, dans, konuşma. null verince normale döner.</summary>
        public void Act(AnimationClip clip)
        {
            if (clip == acting) return;
            acting = clip;
            if (clip == null) return;
            actOnB = !actOnB;
            actTime = 0f;
            SetClip(actOnB ? Slot.ActB : Slot.ActA, clip);
        }

        /// <summary>Açıkken karakter kendi hareketine bakıp yürür. Pose çağıran betik bunu kapatmalı, yoksa her kare iki kez canlandırılır.</summary>
        public bool SelfDriven { get => selfDriven; set => selfDriven = value; }

        /// <param name="sure">Son çağrıdan beri geçen süre. Uzaktaki karakter birkaç karede bir canlandırılırken verilir, 0 ise bu karenin süresi.</param>
        public void Pose(CharacterPose pose, float sure = 0f)
        {
            var dt = sure > 0f ? sure : Time.deltaTime;
            if (dt <= 0f) return;

            var local = transform.InverseTransformDirection(pose.Velocity);
            var flat = new Vector3(local.x, 0f, local.z);
            var speed = flat.magnitude;
            phase = pose.StridePhase ?? phase + speed * 2f / CycleLength(speed) * dt;

            move = PlayerView.Damp(move, Mathf.Clamp01((speed - 0.15f) / 0.8f), 13f, dt);
            crouch = PlayerView.Damp(crouch, pose.Crouching && !pose.Sliding ? 1f : 0f, 13f, dt);
            slide = PlayerView.Damp(slide, pose.Sliding ? 1f : 0f, 13f, dt);
            armed = PlayerView.Damp(armed, held != null ? 1f : 0f, 12f, dt);
            stance = PlayerView.Damp(stance, held != null ? held.stance : 0f, 12f, dt);
            act = PlayerView.Damp(act, acting != null ? 1f : 0f, 9f, dt);
            actBlend = PlayerView.Damp(actBlend, actOnB ? 1f : 0f, 9f, dt);
            UpdateAir(pose, local.y, dt);
            UpdateHeading(flat, speed, dt);
            var acceleration = Vector3.ClampMagnitude((flat - lastVelocity) / dt, 45f);
            lastVelocity = flat;
            lean = Vector3.Lerp(lean, Vector3.ClampMagnitude(acceleration * 0.28f, 11f), 1f - Mathf.Exp(-9f * dt));

            var gait = PlayClips(speed, dt);
            ReadFoot(right);
            ReadFoot(left);
            var hipYaw = PoseBody(pose);
            PoseLegs(gait, hipYaw, dt);
            PoseHead(pose);
            ApplyFlinch(dt);
            if (relaxed) Relax();
            PoseHeld(pose, dt);
            Blink();
        }

        void UpdateAir(CharacterPose pose, float verticalSpeed, float dt)
        {
            var airborne = !pose.Grounded && !pose.Sliding;
            if (airborne) fallSpeed = Mathf.Max(0f, -verticalSpeed);
            else if (fallSpeed > 0f)
            {
                landing.Push(Vector3.down * Mathf.Min(fallSpeed * 0.42f, 5f));
                fallSpeed = 0f;
            }
            climb = PlayerView.Damp(climb, airborne ? verticalSpeed : 0f, 12f, dt);
            air = PlayerView.Damp(air, airborne ? 1f : 0f, 13f, dt);
            landing.Step(Vector3.zero, 14f, 0.75f, dt);
        }

        /// <summary>Gidilen yön. Geriye giderken bacaklar ters döner ve klip tersten oynar.</summary>
        void UpdateHeading(Vector3 flat, float speed, float dt)
        {
            if (speed > 0.3f)
            {
                var target = Mathf.Atan2(flat.x, flat.z) * Mathf.Rad2Deg;
                heading = move < 0.2f ? target : Mathf.LerpAngle(heading, target, 1f - Mathf.Exp(-16f * dt));
            }
            var angle = Mathf.Abs(Mathf.DeltaAngle(0f, heading));
            if (angle > 115f) backwards = true;
            else if (angle < 95f) backwards = false;
            legsYaw = Mathf.LerpAngle(legsYaw, Mathf.DeltaAngle(0f, heading + (backwards ? 180f : 0f)), 1f - Mathf.Exp(-14f * dt));
        }

        struct Stride
        {
            public float Cycle;
            public float Scale;
            public float PlantStart;
            public float PlantEnd;
        }

        /// <summary>Kliplerin ağırlığını ve anını seçer. Tüm yürüyüşler aynı adım sayacına bağlıdır.</summary>
        Stride PlayClips(float speed, float dt)
        {
            var toJog = Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(1.4f, 3.4f, speed));
            var toSprint = Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(4.8f, 8f, speed));
            // Hızlı çömelmede adımlar koşudan gelir, kalça kodla alçalır
            var hurry = crouch * 0.62f * Mathf.InverseLerp(0.8f, 3f, speed);
            var stand = 1f - crouch;
            var w = new Vector4((1f - toJog) * stand, toJog * (1f - toSprint) * stand + hurry, toSprint * stand, crouch - hurry);
            float Mix(float a, float b, float c, float d) => Vector4.Dot(w, new Vector4(a, b, c, d));

            var ground = (1f - air) * (1f - slide) * (1f - act);
            squat = hurry * 0.27f * move * ground;
            weights[(int)Slot.Idle] = ground * (1f - move) * (1f - crouch);
            weights[(int)Slot.CrouchIdle] = ground * (1f - move) * crouch;
            weights[(int)Slot.Walk] = ground * move * w.x;
            weights[(int)Slot.Jog] = ground * move * w.y;
            weights[(int)Slot.Sprint] = ground * move * w.z;
            weights[(int)Slot.CrouchWalk] = ground * move * w.w;
            weights[(int)Slot.Air] = air * (1f - slide) * (1f - act);
            weights[(int)Slot.Slide] = slide * (1f - act);
            weights[(int)Slot.ActA] = slots[(int)Slot.ActA].IsValid() ? act * (1f - actBlend) : 0f;
            weights[(int)Slot.ActB] = slots[(int)Slot.ActB].IsValid() ? act * actBlend : 0f;

            var cycle = Mathf.Repeat(phase * 0.5f, 1f);
            if (backwards) cycle = 1f - cycle;
            void Set(Slot slot, float time) => slots[(int)slot].SetTime(time);
            Set(Slot.Idle, Mathf.Repeat(Time.time, idle.length));
            Set(Slot.CrouchIdle, Mathf.Repeat(Time.time, crouchIdle.length));
            Set(Slot.Walk, cycle * walk.clip.length);
            Set(Slot.Jog, cycle * jog.clip.length);
            Set(Slot.Sprint, cycle * sprint.clip.length);
            Set(Slot.CrouchWalk, cycle * crouchWalk.clip.length);
            Set(Slot.Air, Mathf.Lerp(0.95f, 0.28f, Mathf.InverseLerp(-7f, 8f, climb)) * jump.length);
            Set(Slot.Slide, Mathf.Repeat(Time.time, slideLoop.length));
            if (acting != null)
            {
                actTime += dt;
                if (!acting.isLooping && actTime > acting.length - 0.15f) acting = null;
                else Set(actOnB ? Slot.ActB : Slot.ActA, acting.isLooping ? Mathf.Repeat(actTime, acting.length) : actTime);
            }

            for (var i = 0; i < weights.Length; i++)
                if (slots[i].IsValid()) mixer.SetInputWeight(i, weights[i]);
            graph.Evaluate(0f);

            var natural = Mix(walk.cycle, jog.cycle, sprint.cycle, crouchWalk.cycle);
            return new Stride
            {
                Cycle = cycle,
                Scale = Mathf.Lerp(1f, CycleLength(speed) / natural, move * ground),
                PlantStart = Mix(walk.plantStart, jog.plantStart, sprint.plantStart, crouchWalk.plantStart),
                PlantEnd = Mix(walk.plantEnd, jog.plantEnd, sprint.plantEnd, crouchWalk.plantEnd),
            };
        }

        void ReadFoot(Foot foot)
        {
            foot.Position = transform.InverseTransformPoint(foot.End.position);
            if (relaxed) foot.Position.x *= Mathf.Lerp(1f, 0.55f, Mathf.InverseLerp(0.65f, 0.82f, transform.InverseTransformPoint(hips.position).y));   // otururken dokunma
            foot.Rotation = Quaternion.Inverse(transform.rotation) * foot.End.rotation;
        }

        /// <summary>Kemiği karakterin eksenlerinde döndürür (derece: öne eğilme, sağa dönme, sola yatma).</summary>
        void Turn(Transform bone, float pitch, float yaw, float roll)
        {
            var root = transform.rotation;
            bone.rotation = root * Quaternion.Euler(pitch, yaw, roll) * Quaternion.Inverse(root) * bone.rotation;
        }

        /// <summary>Kalça gidilen yöne, göğüs bakılan yöne döner. Hızlanırken öne, dururken arkaya yatar.</summary>
        Spring flinch, headFlinch;
        bool flinching;

        /// <summary>Vurulunca irkilme: gövde merminin gittiği yöne bükülür, omuz döner, baş arkadan gelir. yon dünyada, guc 1 tüfek mermisi.</summary>
        public void Flinch(Vector3 yon, float guc = 1f, bool kafa = false)
        {
            var d = transform.InverseTransformDirection(yon);
            var yan = UnityEngine.Random.value < 0.5f ? -1f : 1f;
            var it = new Vector3(d.z * 430f, yan * 260f, -d.x * 430f) * Mathf.Clamp(guc, 0.3f, 3f);
            flinch.Push(it * (kafa ? 0.5f : 1f));
            headFlinch.Push(it * (kafa ? 1.5f : -0.4f));
            flinching = true;
        }

        void ApplyFlinch(float dt)
        {
            if (!flinching) return;
            flinch.Step(Vector3.zero, 12f, 0.55f, dt);
            headFlinch.Step(Vector3.zero, 14f, 0.45f, dt);
            var f = Vector3.ClampMagnitude(flinch.Value, 32f);
            var h = Vector3.ClampMagnitude(headFlinch.Value, 38f);
            foreach (var bone in new[] { spine, chest, upperChest }) Turn(bone, f.x / 3f, f.y / 3f, f.z / 3f);
            Turn(head, h.x, h.y * 0.6f, h.z);
            flinching = f.sqrMagnitude + h.sqrMagnitude > 0.05f;
        }

        float PoseBody(CharacterPose pose)
        {
            var free = 1f - act;
            var hipYaw = Mathf.Lerp(Mathf.Clamp(legsYaw * 0.55f, -50f, 50f) * move, Mathf.Clamp(legsYaw, -70f, 70f), slide) * (1f - air * 0.6f) * free;
            var root = transform.rotation;
            var dip = Mathf.Clamp(landing.Value.y, -0.34f, 0.06f) * free * (1f - slide);
            hips.position += transform.up * (dip - sink - squat);
            Turn(hips, 0f, hipYaw, 0f);

            // Silah tutarken göğüs klipteki savrulmayı azaltıp nişan duruşuna geçer
            var steady = armed * free * 0.7f;
            var pitch = pose.LookPitch * 0.3f + lean.z * (1f - slide) - dip * 45f + slide * 34f;
            var turn = (stance * armed - hipYaw) * free;
            foreach (var bone in new[] { spine, chest, upperChest })
                Turn(bone, pitch * free / 3f, turn / 3f, -lean.x * free / 3f);
            var straight = root * Quaternion.Euler(pose.LookPitch * 0.35f + lean.z + crouch * 24f - slide * 8f - dip * 45f + 5f * move, stance, -lean.x) * chestRest;
            upperChest.rotation = Quaternion.Slerp(upperChest.rotation, straight, steady);
            return hipYaw;
        }

        void PoseLegs(Stride stride, float hipYaw, float dt)
        {
            var ground = (1f - air) * (1f - slide) * (1f - act);
            var along = Mathf.Lerp(hipYaw, legsYaw, move * ground);
            var need = Mathf.Max(
                PlaceFoot(right, left, stride, Mathf.Repeat(stride.Cycle - 0.5f, 1f), hipYaw, along, ground, dt),
                PlaceFoot(left, right, stride, stride.Cycle, hipYaw, along, ground, dt));
            // Ayak yetişemiyorsa kalça biraz iner
            sink = PlayerView.Damp(sink, Mathf.Clamp(sink + need, 0f, 0.22f) * ground, 20f, dt);
        }

        /// <summary>Ayağı klipteki yerinden gidilen yöne taşır, yere basarken dünyada sabitler. Bacak kısa kalırsa eksiği döndürür.</summary>
        float PlaceFoot(Foot foot, Foot other, Stride stride, float cycle, float hipYaw, float along, float ground, float dt)
        {
            var lateral = Quaternion.Euler(0f, hipYaw, 0f) * new Vector3(foot.Position.x, 0f, 0f);
            var forward = Quaternion.Euler(0f, along, 0f) * new Vector3(0f, 0f, foot.Position.z * stride.Scale);
            var target = transform.TransformPoint(lateral + forward + Vector3.up * foot.Position.y);
            var yaw = Mathf.Lerp(hipYaw, along, 0.7f);
            var turned = transform.rotation * Quaternion.Euler(0f, yaw, 0f) * foot.Rotation;
            var toe = turned * foot.Toe;

            // Taban zeminin altına inmesin
            var low = Mathf.Min(transform.InverseTransformPoint(target + toe).y - ToeHeight, foot.Position.y - AnkleHeight);
            if (low < 0f) target -= transform.up * (low * ground);
            var bodyYaw = transform.eulerAngles.y;
            var up = transform.up;

            var still = move < 0.12f && ground > 0.6f;
            var planted = ground > 0.6f && (still || (cycle > stride.PlantStart && cycle < stride.PlantEnd));
            if (!planted)
            {
                foot.Planted = false;
                foot.Step = 1f;
                foot.Offset = Vector3.Lerp(foot.Offset, Vector3.zero, 1f - Mathf.Exp(-13f * dt));
                foot.YawOffset = Mathf.LerpAngle(foot.YawOffset, 0f, 1f - Mathf.Exp(-13f * dt));
            }
            else
            {
                if (!foot.Planted)
                {
                    foot.Planted = true;
                    foot.Locked = target + toe + foot.Offset;
                    foot.LockedYaw = bodyYaw + foot.YawOffset;
                }
                foot.Offset = Vector3.ProjectOnPlane(foot.Locked - target - toe, up);
                foot.YawOffset = still ? Mathf.DeltaAngle(bodyYaw, foot.LockedYaw) : Mathf.LerpAngle(foot.YawOffset, 0f, 1f - Mathf.Exp(-10f * dt));

                // Yerinde dönünce ayaklar sırayla adım atıp yetişir
                if (still && foot.Step >= 1f && other.Step >= 1f && (foot.Offset.magnitude > 0.14f || Mathf.Abs(foot.YawOffset) > 38f)) foot.Step = 0f;
                if (foot.Step < 1f)
                {
                    foot.Step = Mathf.Min(1f, foot.Step + dt / 0.24f);
                    var t = 1f - Mathf.Exp(-16f * dt * (0.4f + foot.Step));
                    foot.Locked = Vector3.Lerp(foot.Locked, target + toe, t);
                    foot.LockedYaw = Mathf.LerpAngle(foot.LockedYaw, bodyYaw, t);
                    target += up * (Mathf.Sin(foot.Step * Mathf.PI) * 0.07f);
                }
                else if (foot.Offset.magnitude > (still ? 0.6f : 0.4f)) foot.Planted = false;
            }

            var end = target + foot.Offset * ground;
            var rotation = Quaternion.AngleAxis(foot.YawOffset * ground, up) * turned;
            var length = Vector3.Distance(foot.Upper.position, foot.Lower.position) + Vector3.Distance(foot.Lower.position, foot.End.position);
            var hip = foot.Upper.position;
            var flat = Vector3.ProjectOnPlane(end - hip, up).magnitude;
            var height = Vector3.Dot(hip - end, up);
            var missing = planted ? height - Mathf.Sqrt(Mathf.Max(0.01f, length * length * 0.985f - flat * flat)) : -0.02f;

            var knee = foot.Lower.position - Vector3.Lerp(hip, foot.End.position, 0.5f)
                + transform.rotation * Quaternion.Euler(0f, yaw + foot.YawOffset * 0.5f, 0f) * new Vector3(foot.Side * 0.01f, 0f, 0.06f);
            Reach(foot.Upper, foot.Lower, foot.End, end, knee);
            foot.End.rotation = rotation;
            return missing;
        }

        void PoseHead(CharacterPose pose)
        {
            var look = transform.rotation * Quaternion.Euler(Mathf.Clamp(pose.LookPitch, -60f, 55f), 0f, -lean.x * 0.3f);
            var free = 1f - act;
            neck.rotation = Quaternion.Slerp(neck.rotation, look * neckRest, 0.45f * free);
            head.rotation = Quaternion.Slerp(head.rotation, look * headRest, 0.88f * free);
        }

        void PoseHeld(CharacterPose pose, float dt)
        {
            if (held != null)
            {
                var aim = transform.rotation * Quaternion.Euler(pose.LookPitch, 0f, 0f);
                var bounce = Mathf.Cos(phase * Mathf.PI * 2f) * 0.012f * move;
                held.transform.SetPositionAndRotation(upperChest.position + aim * (held.holdPosition + Vector3.up * bounce), aim * Quaternion.Euler(0f, 0f, -lean.x * 0.5f));
            }
            HoldWith(rightArm, held != null ? held.rightHand : null, dt);
            HoldWith(leftArm, held != null ? held.leftHand : null, dt);
        }

        void Relax()
        {
            var inward = 11f * (1f - act) * (1f - air);
            Turn(rightArm.Upper, 0f, 0f, -inward);
            Turn(leftArm.Upper, 0f, 0f, inward);
            for (var i = 0; i < 30; i++)
            {
                var arm = i < 15 ? rightArm : leftArm;
                arm.Fingers[i % 15].localRotation = Quaternion.Slerp(arm.FingerRest[i % 15], arm.Fingers[i % 15].localRotation, 0.42f);
            }
        }

        /// <summary>Bileği kavrama noktasına götürür, ön kolu ele göre burar, parmakları kapatır.</summary>
        void HoldWith(Arm arm, HandGrip grip, float dt)
        {
            var has = grip != null && grip.wrist != null;
            arm.Weight = has ? PlayerView.Damp(arm.Weight, 1f, 14f, dt) : 0f;
            if (!has) return;

            var root = transform.rotation;
            var side = Vector3.right * arm.Side;
            var wrist = grip.wrist;
            var upper = arm.Upper.rotation;
            var lower = arm.Lower.rotation;
            var hand = arm.Hand.rotation;
            var a = Vector3.Distance(arm.Upper.position, arm.Lower.position);
            var b = Vector3.Distance(arm.Lower.position, arm.Hand.position);
            var pole = root * new Vector3(arm.Side * 0.75f, -1f, -0.35f);
            var joint = Joint(arm.Upper.position, wrist.position, a, b, pole, out var end);

            var solvedUpper = root * Quaternion.FromToRotation(side, Quaternion.Inverse(root) * (joint - arm.Upper.position)) * arm.UpperRest;
            var thumb = wrist.right * -arm.Side;
            var solvedLower = Quaternion.LookRotation(end - joint, thumb) * Quaternion.Inverse(Quaternion.LookRotation(side, Vector3.forward)) * arm.LowerRest;
            var solvedHand = wrist.rotation * Quaternion.Inverse(Quaternion.LookRotation(side, Vector3.up)) * arm.HandRest;
            arm.Upper.rotation = Quaternion.Slerp(upper, solvedUpper, arm.Weight);
            arm.Lower.rotation = Quaternion.Slerp(lower, solvedLower, arm.Weight);
            arm.Hand.rotation = Quaternion.Slerp(hand, solvedHand, arm.Weight);

            if (grip.fingers == null || grip.fingers.Length != 15) return;
            for (var i = 0; i < 15; i++)
            {
                var parent = arm.FingerParentRest[i];
                var curled = Quaternion.Inverse(parent) * grip.fingers[i] * parent * arm.FingerRest[i];
                arm.Fingers[i].localRotation = Quaternion.Slerp(arm.Fingers[i].localRotation, curled, arm.Weight);
            }
        }

        void Blink()
        {
            if (eyes == null && (lids == null || lids.Length == 0)) return;
            var since = Time.time - nextBlink;
            if (since > 0.16f) nextBlink = Time.time + (UnityEngine.Random.value < 0.2f ? 0.12f : UnityEngine.Random.Range(1.8f, 5f));
            var open = since > 0f && since < 0.16f ? Mathf.Abs(since / 0.08f - 1f) : 1f;
            if (eyes != null) eyes.localScale = new Vector3(1f, Mathf.Max(0.06f, open), 1f);
            for (var i = 0; lids != null && i < lids.Length; i++) lids[i].localPosition = lidRest[i] + headUp * ((i < 2 ? -0.0085f : 0.002f) * (1f - open));
        }

        /// <summary>İki kemikli uzvun dirsek/diz noktası. end, yetişebildiği uçtur.</summary>
        static Vector3 Joint(Vector3 root, Vector3 target, float a, float b, Vector3 pole, out Vector3 end)
        {
            var to = target - root;
            var distance = Mathf.Clamp(to.magnitude, Mathf.Abs(a - b) + 0.02f, (a + b) * 0.999f);
            var direction = to.sqrMagnitude > 1e-6f ? to.normalized : Vector3.down;
            end = root + direction * distance;
            var cos = Mathf.Clamp((a * a + distance * distance - b * b) / (2f * a * distance), -1f, 1f);
            return root + direction * (a * cos) + Vector3.ProjectOnPlane(pole, direction).normalized * (a * Mathf.Sqrt(1f - cos * cos));
        }

        static void Reach(Transform upper, Transform lower, Transform end, Vector3 target, Vector3 pole)
        {
            var joint = Joint(upper.position, target, Vector3.Distance(upper.position, lower.position), Vector3.Distance(lower.position, end.position), pole, out var reached);
            upper.rotation = Quaternion.FromToRotation(lower.position - upper.position, joint - upper.position) * upper.rotation;
            lower.rotation = Quaternion.FromToRotation(end.position - lower.position, reached - lower.position) * lower.rotation;
        }
    }
}
