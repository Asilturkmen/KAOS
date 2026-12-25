using UnityEngine;

namespace Kaos
{
    /// <summary>Oyuncunun sesleri. Dışarıdan: KaosPlayer.Local.Sounds.Play(clip)</summary>
    [RequireComponent(typeof(AudioSource))]
    public class PlayerSounds : MonoBehaviour
    {
        [SerializeField] AudioClip step;
        [SerializeField] AudioClip slide;
        [SerializeField] AudioClip land;
        [SerializeField] AudioClip hit;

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
            motor.SlideStarted += () => Play(slide, 0.5f, 0.05f);
            motor.Landed += fallSpeed => { if (fallSpeed > 4f) Play(land, Mathf.Clamp01(fallSpeed / 20f), 0.08f); };
            motor.Stepped += () => Play(step, 0.28f * Mathf.Clamp01(motor.Speed / motor.RunSpeed), 0.1f);
            GetComponent<PlayerWeapons>().HitConfirmed += killed => Play(hit, killed ? 0.8f : 0.45f);
        }

        public void Play(AudioClip clip, float volume = 1f, float pitchVariation = 0f)
        {
            if (clip == null) return;
            var source = voices[next];
            next = (next + 1) % voices.Length;
            source.pitch = 1f + Random.Range(-pitchVariation, pitchVariation);
            source.PlayOneShot(clip, volume);
        }
    }
}
