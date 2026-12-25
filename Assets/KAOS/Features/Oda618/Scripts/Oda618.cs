using UnityEngine;
using UnityEngine.Animations;
using UnityEngine.Playables;
using Kaos.BinaIci;

namespace Kaos.Oda618
{
    /// <summary>Prime Living 6. kat A618: odaya girince kadın oyuncuya döner ve seslenir. Başka katta veya odada yoktur.</summary>
    public class Oda618 : MonoBehaviour
    {
        const int KatNo = 6;
        const float SoruBaslar = 2.28f;
        const string Agiz = "10047777777777776444233333333333333333333300000001000000023777467626774389994323322211123799962333333332344333333333311";   // ses.py basar
        static readonly Vector3 Yer = new(-0.45f, 0.012f, 4.3f);   // oda ekseninde: kapı z = 0, pencere z = 8.1

        [SerializeField] GameObject kadin;
        [SerializeField] AnimationClip bekleme, konusma;
        [SerializeField] AudioSource ses;

        Bina bina;
        Transform oda, kafa, cene, kapakSag, kapakSol;
        Renderer odaCizim;
        Quaternion ceneDurus, sagDurus, solDurus;
        PlayableGraph graph;
        AnimationMixerPlayable mixer;
        bool odada;
        float gecen = 100f, kirpma = 2f, bekle;
        GUIStyle yazi;

        void Start()
        {
            var animator = kadin.GetComponentInChildren<Animator>();
            foreach (var t in kadin.GetComponentsInChildren<Transform>(true))
            {
                if (t.name == "Head") kafa = t;
                else if (t.name == "Cene") cene = t;
                else if (t.name == "Kapak_r") kapakSag = t;
                else if (t.name == "Kapak_l") kapakSol = t;
            }
            (ceneDurus, sagDurus, solDurus) = (cene.localRotation, kapakSag.localRotation, kapakSol.localRotation);
            graph = PlayableGraph.Create("Oda618");
            mixer = AnimationMixerPlayable.Create(graph, 2);
            graph.Connect(AnimationClipPlayable.Create(graph, bekleme), 0, mixer, 0);
            graph.Connect(AnimationClipPlayable.Create(graph, konusma), 0, mixer, 1);
            mixer.SetInputWeight(0, 1f);
            AnimationPlayableOutput.Create(graph, "Govde", animator).SetSourcePlayable(mixer);
            graph.Play();
            kadin.SetActive(false);
        }

        void OnDestroy() { if (graph.IsValid()) graph.Destroy(); }

        bool Bul()
        {
            if (oda) return true;
            foreach (var b in FindObjectsByType<Bina>())
            {
                var t = b.transform.Find("Kat/Oda B18");
                if (b.name != "Prime Living" || !t) continue;
                (bina, oda) = (b, t);
                odaCizim = t.GetComponentInChildren<Renderer>();
                transform.SetParent(t, false);   // taşınan katla birlikte gider
                transform.SetLocalPositionAndRotation(Yer, Quaternion.Euler(0f, 180f, 0f));
                return true;
            }
            return false;
        }

        void Update()
        {
            if (!Bul()) return;
            var gorunur = bina.Kat == KatNo && odaCizim.enabled;
            if (kadin.activeSelf != gorunur) kadin.SetActive(gorunur);

            var oyuncu = KaosPlayer.Local;
            if (!oyuncu) return;
            var p = oda.InverseTransformPoint(oyuncu.transform.position);
            var simdi = gorunur && Mathf.Abs(p.x) < 1.82f && p.z > 0.25f && p.z < 8.1f && p.y > -0.5f && p.y < 2.5f;
            bekle -= Time.deltaTime;
            if (simdi && !odada && bekle <= 0f)
            {
                gecen = -0.35f;
                ses.PlayDelayed(0.35f);
                bekle = 8f;
            }
            if (!simdi && odada) { ses.Stop(); gecen = 100f; }
            odada = simdi;
            gecen += Time.deltaTime;

            var konusuyor = gecen > 0f && gecen < ses.clip.length;
            var agirlik = Mathf.MoveTowards(mixer.GetInputWeight(1), konusuyor ? 1f : 0f, Time.deltaTime * 3f);
            mixer.SetInputWeight(0, 1f - agirlik);
            mixer.SetInputWeight(1, agirlik);

            if (!simdi) return;
            var yon = oda.InverseTransformPoint(oyuncu.transform.position) - transform.localPosition;
            yon.y = 0f;
            if (yon.sqrMagnitude > 0.04f) transform.localRotation = Quaternion.RotateTowards(transform.localRotation, Quaternion.LookRotation(yon), 140f * Time.deltaTime);
        }

        // klipten sonra: başı oyuncuya, ağzı sese, göz kapağını kırpmaya göre çevirir
        void LateUpdate()
        {
            if (!kadin.activeSelf) return;
            var eksen = transform.right;
            var kam = Camera.main;
            if (kam && odada)
            {
                var hedef = Quaternion.FromToRotation(transform.forward, kam.transform.position - kafa.position);
                kafa.rotation = Quaternion.RotateTowards(Quaternion.identity, hedef, 35f) * kafa.rotation;
                eksen = hedef * eksen;
            }
            var i = (int)(gecen * 25f);
            var acik = gecen >= 0f && i < Agiz.Length ? (Agiz[i] - '0') / 9f : 0f;
            cene.localRotation = ceneDurus;
            cene.rotation = Quaternion.AngleAxis(acik * 7f, eksen) * cene.rotation;

            kirpma -= Time.deltaTime;
            if (kirpma < -0.14f) kirpma = Random.Range(1.6f, 4.5f);
            var kapali = kirpma < 0f ? Mathf.Sin(-kirpma / 0.14f * Mathf.PI) * 55f : 0f;
            kapakSag.localRotation = sagDurus;
            kapakSol.localRotation = solDurus;
            kapakSag.rotation = Quaternion.AngleAxis(kapali, eksen) * kapakSag.rotation;
            kapakSol.rotation = Quaternion.AngleAxis(kapali, eksen) * kapakSol.rotation;
        }

        void OnGUI()
        {
            if (!odada || KaosPlayer.Local.MenuOpen || gecen < 0f || gecen > ses.clip.length + 1f) return;
            yazi ??= new GUIStyle(GUI.skin.label) { alignment = TextAnchor.MiddleCenter, fontStyle = FontStyle.Bold };
            yazi.fontSize = Mathf.RoundToInt(Screen.height * 0.034f);
            var metin = gecen < SoruBaslar ? "Meeerrtiiim!" : "Nerede kaldın yakışıklı?";
            var kutu = new Rect(0f, Screen.height * 0.72f, Screen.width, yazi.fontSize * 2f);
            yazi.normal.textColor = new Color(0f, 0f, 0f, 0.8f);
            GUI.Label(new Rect(kutu.x + 2f, kutu.y + 2f, kutu.width, kutu.height), metin, yazi);
            yazi.normal.textColor = new Color(1f, 0.93f, 0.95f);
            GUI.Label(kutu, metin, yazi);
        }
    }
}
