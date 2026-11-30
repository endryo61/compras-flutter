# 🛒 Compras — Flutter + SQLite

Aplicativo de lista de compras desenvolvido para a disciplina **Desenvolvimento para Dispositivos Móveis (2026)** — Tecnologia em Sistemas para Internet, IFB.
Implementa o tutorial integrador da **Aula 15**: arquitetura em camadas, Riverpod, SQLite, sincronização com conectividade intermitente, navegação declarativa, ligação profunda e canal de plataforma em Kotlin.

**Autor:** Endryo Matos dos Santos — 242016600031

## 📱 App funcionando

| Lista | Novo item | Sobre |
|:---:|:---:|:---:|
| ![Lista](docs/print_lista.png) | ![Formulário](docs/print_item.png) | ![Sobre](docs/print_sobre.png) |

## ⬇️ Download do APK

Baixe o APK na aba **[Releases](../../releases/latest)** deste repositório (`compras-endryo.apk`).
Para instalar: abra o arquivo no celular e autorize "Instalar apps desconhecidos" quando o Android pedir.

## ✨ Funcionalidades

- Cadastro de itens com nome, categoria, quantidade e observação (com validação)
- Marcar como comprado e excluir arrastando o cartão
- Edição em tela própria, com confirmação ao sair com alterações não salvas
- Persistência em **SQLite** no aparelho
- Envio das alterações a um servidor **simulado**, com nova tentativa automática (backoff exponencial + jitter) e indicação de itens pendentes
- Aviso de falta de rede e sincronização automática quando a conexão volta
- Ligação profunda: `compras://app/item/<id>` abre o item direto
- Tela "Sobre" com autoria, dados do aparelho (via Kotlin) e data de criação do banco
- Grade responsiva de 1, 2 ou 3 colunas, tema claro/escuro e acessibilidade (TalkBack, fonte ampliada)

## 🏗️ Arquitetura

O projeto usa **arquitetura em camadas** com dependências apontando sempre para o **domínio**:

```mermaid
flowchart TD
    A[Apresentação<br/>telas, componentes, providers Riverpod, rotas] --> B[Domínio<br/>Item, regras, contrato ItemRepository]
    C[Dados<br/>SQLite, mapper, serviço remoto, sincronizador, canal nativo] --> B
    A -. injeção via providers .-> C
```

### Camadas

| Camada | Pasta | Responsabilidade |
|---|---|---|
| **Domínio** | `lib/dominio/` | O que o app **é**: entidade `Item` imutável, regras puras (validação, ordenação, resumo) e o contrato `ItemRepository`. Não importa Flutter nem SQLite → testável com Dart puro. |
| **Dados** | `lib/dados/` | Como os dados são **guardados e enviados**: `BancoDeDados` (SQLite), `item_mapper` (entidade ⇄ linha), `ItemRepositorySqlite` (implementa o contrato), `Sincronizador`, `comNovaTentativa`, serviço remoto simulado e `MethodChannel`. |
| **Apresentação** | `lib/apresentacao/` | Como o app **aparece**: telas, componentes, rotas (`go_router`) e estado (`flutter_riverpod`). `providers.dart` é o único lugar que conhece as classes concretas da camada de dados. |
| **Configuração** | `lib/config/identidade.dart` | Nome, autoria, cor do tema e categorias em um arquivo só. |

### Decisões principais

- **Inversão de dependência:** as telas dependem do contrato `ItemRepository`, não do SQLite. Nos testes, o SQLite é trocado por um repositório em memória via `overrides` do `ProviderScope`.
- **Estado com Riverpod:** `AsyncNotifier` (lista de itens), `Notifier` (estado da sincronização), `StreamProvider` (conectividade) e `FutureProvider` (dados do aparelho e do banco). A UI trata `loading / error / data` com `.when`.
- **SQLite:** esquema com `CHECK`, índice em `sincronizado` e tabela `metadados`. Parâmetros `?` evitam injeção de SQL. A fábrica do banco é injetada (permite testar com `sqflite_common_ffi`).
- **Sincronização:** cada item pendente é enviado de forma independente; só é marcado como enviado após confirmação, usando **concorrência otimista** (`WHERE id = ? AND atualizado_em = ?`) para não perder edições feitas durante o envio.
- **Conectividade intermitente:** backoff exponencial com jitter só para `FalhaTransitoria`; offline não bloqueia o uso (dados continuam no SQLite).
- **Navegação:** rotas aninhadas em `/` (pilha correta ao abrir por ligação profunda) e `PopScope` para confirmar o descarte de alterações.
- **Canal de plataforma:** `MethodChannel('compras/dispositivo')` ↔ `MainActivity.kt` retorna fabricante, modelo, versão do Android e bateria.

### Estrutura de pastas

```
lib/
├── main.dart · app.dart
├── config/identidade.dart
├── dominio/        item.dart · regras_item.dart · item_repository.dart
├── dados/
│   ├── local/      banco_de_dados.dart · item_mapper.dart · item_repository_sqlite.dart
│   ├── remoto/     nova_tentativa.dart · servico_remoto_simulado.dart
│   ├── plataforma/ dispositivo_nativo.dart
│   └── sincronizador.dart
└── apresentacao/
    ├── providers.dart · rotas.dart
    ├── telas/       tela_lista · tela_item · tela_sobre · tela_nao_encontrada
    └── componentes/ cartao_item · faixa_offline
test/               domínio · nova tentativa · repositório SQLite · fluxo de interface
android/            MainActivity.kt · AndroidManifest.xml (intent-filter compras://)
```

## ▶️ Como executar

Para rodar localmente é preciso gerar a pasta `android/` (`flutter create --org br.com.endryo --platforms android .` e aplicar `tools/aplicar_android.py`). Depois:

```bash
flutter pub get
flutter run                 # emulador ou celular
flutter analyze
flutter test                # 16 testes
flutter build apk           # build/app/outputs/flutter-apk/app-release.apk
```

Teste da ligação profunda:

```bash
adb shell am start -W -a android.intent.action.VIEW -d "compras://app/item/1" br.com.endryo.compras
```


## 🤖 Build automático (GitHub Actions)

O repositório guarda só o código-fonte (`lib/`, `test/`, `pubspec.yaml`) e os arquivos Android personalizados (`android_extra/`).
A cada push, o workflow [`build-apk.yml`](.github/workflows/build-apk.yml):

1. instala Java e Flutter;
2. gera a pasta `android/` com `flutter create` e aplica o `MainActivity.kt` e o `intent-filter` (`tools/aplicar_android.py`);
3. roda `flutter analyze` e `flutter test`;
4. compila o APK de release;
5. em tags `v*`, publica o APK na aba **Releases**.

## 🧰 Tecnologias

Flutter · Dart · Riverpod · go_router · sqflite · connectivity_plus · Kotlin (MethodChannel)
