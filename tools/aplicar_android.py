"""Aplica as personalizações Android depois do `flutter create`:
 - nome curto do app no inicializador (android:label)
 - intent-filter da ligação profunda compras://app/...
 - MainActivity.kt com o canal de plataforma (Kotlin)
Executado pelo GitHub Actions (.github/workflows/build-apk.yml)."""
import pathlib
import re
import shutil

base = pathlib.Path('android/app/src/main')

# 1) Manifesto
manifesto = base / 'AndroidManifest.xml'
xml = manifesto.read_text(encoding='utf-8')
xml = re.sub(r'android:label="[^"]*"', 'android:label="Compras"', xml, count=1)
if 'android:scheme="compras"' not in xml:
    filtro = pathlib.Path('android_extra/intent_filter_deeplink.xml').read_text(encoding='utf-8')
    # insere depois do primeiro </intent-filter> (o MAIN/LAUNCHER)
    xml = xml.replace('</intent-filter>', '</intent-filter>\n' + filtro, 1)
manifesto.write_text(xml, encoding='utf-8')

# 2) MainActivity.kt (mesmo pacote do applicationId: br.com.endryo.compras)
destino = base / 'kotlin/br/com/endryo/compras'
destino.mkdir(parents=True, exist_ok=True)
shutil.copy('android_extra/MainActivity.kt', destino / 'MainActivity.kt')
print('Android personalizado com sucesso.')
