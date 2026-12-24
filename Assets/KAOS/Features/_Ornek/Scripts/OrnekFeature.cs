using UnityEngine;

namespace Kaos.Ornek
{
    /// <summary>Kopyalanacak örnek: merkeze yakın bir yere, E ile zıplatılan bir küp koyar.</summary>
    public class OrnekFeature : MonoBehaviour, IInteractable
    {
        Rigidbody body;

        public string Prompt => "Zıplat";

        void Start()
        {
            body = GetComponent<Rigidbody>();
            transform.position = KaosGame.RandomPoint(15f) + Vector3.up * 2f;
        }

        public void Interact(KaosPlayer player) => body.AddForce(Vector3.up * 8f, ForceMode.VelocityChange);
    }
}
