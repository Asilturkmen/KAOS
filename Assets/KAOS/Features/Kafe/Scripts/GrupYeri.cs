namespace Kaos.Kafe
{
    /// <summary>
    /// Espresso grubunun kol veya fincan yeri. Kahve akarken kilitlidir.
    /// Kol, altındaki fincanın önünü kapatır: elde fincan varken veya kahve hazırken kola bakmak da fincana sayılır.
    /// </summary>
    public class GrupYeri : Yer
    {
        public EspressoGrubu Grup { get; set; }
        public override bool Kilitli => Grup != null && Grup.Calisiyor;

        bool Aktar => Grup != null && Grup.Tepsi != this && (Kafe.Eldeki is { Kap: true } || Kafe.ElBos && Grup.KahveHazir);

        public override string Prompt => Aktar ? Grup.Tepsi.Prompt : base.Prompt;

        public override void Interact(KaosPlayer player)
        {
            if (Aktar) Grup.Tepsi.Interact(player);
            else base.Interact(player);
        }
    }
}
