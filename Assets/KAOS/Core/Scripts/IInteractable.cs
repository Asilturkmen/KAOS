namespace Kaos
{
    /// <summary>Oyuncunun E ile kullanabildiği her şey (araba, silah, kapı...).</summary>
    public interface IInteractable
    {
        /// <summary>Bakınca çıkan yazı. Boşsa yazı görünmez.</summary>
        string Prompt { get; }
        void Interact(KaosPlayer player);
    }
}
