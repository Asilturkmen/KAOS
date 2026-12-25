namespace Kaos.Soygun
{
    /// <summary>İki el dolu: mal gövdenin önünde ayrıca çizilir, bu yüzden eldeki şey boştur. Silah çekilemez.</summary>
    public class TasinanMal : HandItem
    {
        public override string Hint => Soygun.Ornek != null ? Soygun.Ornek.TasimaIpucu : null;
        public override void Tick(HandInput input) { }
    }
}
