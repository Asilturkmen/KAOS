#ifndef KAOS_GOK_INCLUDED
#define KAOS_GOK_INCLUDED
// Göğün bulutsuz rengi. Hem gökyüzü hem uzaktaki dağın önündeki hava bunu okur, ikisi ufukta tek renkte birleşir. Gokyuzu.cs verir.
float4 _KaosGokTepe, _KaosGokUfuk, _KaosGokAlt, _KaosGokGun, _KaosGokAlaca, _KaosGunYon;
float3 KaosGokRengi(float3 d)
{
    float3 gun = _KaosGunYon.xyz; float y = saturate(d.y);
    float3 r = lerp(_KaosGokUfuk.rgb, _KaosGokTepe.rgb, 1 - pow(1 - y, 3.4)); r = lerp(r, _KaosGokAlt.rgb, saturate(-d.y * 6));
    float yan = saturate(dot(normalize(d.xz + 1e-5), normalize(gun.xz + 1e-5)) * .5 + .5), alcak = exp(-abs(d.y) * 5.5);
    r += _KaosGokAlaca.rgb * _KaosGokAlaca.a * (yan * yan * yan * alcak * .62 + pow(yan, 12) * exp(-abs(d.y) * 11) * .8);
    r += float3(.46, .20, .24) * _KaosGokAlaca.a * exp(-abs(d.y - .20) * 6) * (.30 + .70 * yan) * .17;
    float gk = saturate(dot(d, gun)); r += _KaosGokGun.rgb * (pow(gk, 6) * .05 + pow(gk, 40) * .07) * (1 + 1.6 * _KaosGokAlaca.a) * _KaosGokGun.a * (.35 + .65 * alcak);
    return r;
}
#endif
