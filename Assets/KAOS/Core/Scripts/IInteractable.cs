namespace Kaos
{
    /// <summary>Oyuncunun E ile kullanabildiği her şey (araba, silah, kapı...).</summary>
    public interface IInteractable
    {
        string Prompt { get; }
        void Interact(KaosPlayer player);
    }
}
