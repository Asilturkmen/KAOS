using UnityEngine;

namespace Kaos
{
    public enum AdimTuru { Yuru, Kos, Inis, Kay }

    /// <summary>Oyuncunun sesleri. Dışarıdan: KaosPlayer.Local.Sounds.Play(clip)</summary>
    [RequireComponent(typeof(AudioSource))]
    public class PlayerSounds : MonoBehaviour
    {
        [SerializeField] AudioClip step;
        [SerializeField] AudioClip slide;
        [SerializeField] AudioClip land;
        [SerializeField] AudioClip hit;

        /// <summary>Basılan yüzeye göre adım sesi. Features/Ses doldurur; boşsa ya da null dönerse eldeki tek ses çalar.</summary>
        public static System.Func<Vector3, AdimTuru, AudioClip> AdimSec;
        /// <summary>Sesin mikserdeki grubu.</summary>
        public static System.Func<AudioClip, UnityEngine.Audio.AudioMixerGroup> GrupSec;

        // Perde kaynağın tamamını değiştirir: her ses sıradaki kaynaktan çalar ki süren silah yankısı bozulmasın
        readonly AudioSource[] voices = new AudioSource[12];
        int next;

        void Awake()
        {
            var source = voices[0] = GetComponent<AudioSource>();
            for (var i = 1; i < voices.Length; i++)
            {
                var v = voices[i] = gameObject.AddComponent<AudioSource>();
                (v.playOnAwake, v.volume, v.spatialBlend, v.priority, v.outputAudioMixerGroup) = (false, source.volume, source.spatialBlend, source.priority, source.outputAudioMixerGroup);
            }
            var motor = GetComponent<PlayerMotor>();
            motor.SlideStarted += () => Play(Adim(AdimTuru.Kay, slide), 0.5f, 0.05f);
            motor.Landed += fallSpeed => { if (fallSpeed > 4f) Play(Adim(AdimTuru.Inis, land), Mathf.Clamp01(fallSpeed / 20f), 0.08f); };
            motor.Stepped += () => Play(Adim(motor.Speed > 6f ? AdimTuru.Kos : AdimTuru.Yuru, step), 0.34f * Mathf.Lerp(0.45f, 1f, Mathf.Clamp01(motor.Speed / motor.RunSpeed)), 0.07f);
            var weapons = GetComponent<PlayerWeapons>();
            weapons.HitConfirmed += killed =>
            {
                var clip = Weapon.Clip(killed ? "oldurme" : weapons.LastHitHead ? "kafa" : "isabet");
                // Atışın tam üstüne binmesin: 35 ms sonra çalınca hem duyulur hem ses taşmaz
                StartCoroutine(Later(clip ? clip : hit, killed ? 0.85f : 0.55f));
            };
        }

        System.Collections.IEnumerator Later(AudioClip clip, float volume)
        {
            yield return new WaitForSecondsRealtime(0.035f);
            Play(clip, volume, 0.03f);
        }

        AudioClip Adim(AdimTuru tur, AudioClip yedek)
        {
            var c = AdimSec?.Invoke(transform.position, tur);
            return c ? c : yedek;
        }

        public void Play(AudioClip clip, float volume = 1f, float pitchVariation = 0f)
        {
            if (clip == null) return;
            var source = voices[next];
            next = (next + 1) % voices.Length;
            var grup = GrupSec?.Invoke(clip);
            if (grup) source.outputAudioMixerGroup = grup;
            source.pitch = 1f + Random.Range(-pitchVariation, pitchVariation);
            source.PlayOneShot(clip, volume);
        }
    }
}
