![Liquid Memory — SAWM et Basira](assets/hero.svg)

# Liquid Memory · La mémoire des agents qui durent

**Un agent peut changer de sujet. Son histoire doit rester disponible.**

[English](README.md) · [Guide développeur](docs/agents-and-characters.md) · [Documentation Basira](https://basira.sawm.io/documentation)

[Tests et crédits](community/README.fr.md) · [Proposer un rapport par pull request](community/REPORT.fr.md)

**Claude → DeepSeek, puis l’inverse.** Une livraison passe du quai B83 au quai T57. Le modèle suivant retrouve-t-il la correction et la consigne d’origine ? [Rejouer les traces de SAWM hors ligne](community/README.fr.md).

## Reprendre une écriture sans compte Cloud

Vous pouvez utiliser **SQLite, PostgreSQL ou MongoDB** avec le même code
`WorldMemory`. Ces bases conservent les faits, leurs révisions et les reçus.
Si la réponse se perd après une écriture, un nouveau processus peut récupérer
le reçu d’origine sans ajouter de doublon. L’essai SQLite utilise uniquement
la bibliothèque standard de Python 3.10 ou plus récent.

```sh
python3 check_recovery.py sqlite --out sqlite-run.json
python3 verify_recovery.py sqlite-run.json
```

[Essais sur les trois bases et résultats](docs/storage.md) · [Empreintes SHA-256](evidence/storage-v1/SHA256SUMS.txt)

## Connexion à Basira Cloud

Ce dépôt montre comment connecter votre modèle, votre assistant, un employé
numérique ou un personnage à **Basira, TSST et ODVL dans le Cloud**. Le but :
conserver les informations utiles, suivre leurs changements et reprendre une
mission ou un ancien sujet avec des preuves.

La mémoire apporte aussi une continuité aux personnages : votre modèle peut
s'appuyer sur leurs expériences pour faire évoluer **leur caractère, leurs
humeurs et les sentiments qu'ils expriment**. Ces états sont des interprétations
produites par le modèle et mémorisées avec leurs sources ; ODVL ne constitue
pas à lui seul un générateur d'émotions.

## Des mondes qui restent distincts

Une mission, un jeu, un dossier client, le profil d'un personnage : chacun peut
avoir son monde. Ici, chaque monde correspond à une entité Basira. Votre modèle
ou votre application choisit son identifiant ; les recherches utilisent cette
portée explicite.

Exemple : la tasse est d'abord dans la cuisine. L'agent passe à une mission de
travail, puis revient à la maison et enregistre la tasse sur l'étagère. Il peut
retrouver **l'état courant et la trace des anciennes déclarations**, sans
remplacer son dossier professionnel par les objets du jeu.

![Changer de monde et reprendre une tâche avec son historique](assets/continuity.svg)

## Essayer sans clé

```sh
git clone https://github.com/SAWM-io/liquid-memory.git
cd liquid-memory
python demo.py
python -m unittest discover -s tests -v
```

Cette démonstration hors ligne utilise des données fictives et un faux transport
pour tester l'intégration. Elle ne simule pas les moteurs propriétaires et ne
mesure pas leurs performances.

## Brancher Basira Cloud

```sh
python -m pip install -r requirements.txt
python bootstrap_sdk.py
```

Le SDK officiel est téléchargé depuis Basira et vérifié par SHA-256. Définissez
`BASIRA_SPACE` et `BASIRA_KEY` dans votre environnement, puis :

```sh
python demo.py --cloud --state .state/memory.json
```

Ce mode écrit des faits fictifs dans votre espace et utilise son quota. Les
permissions et la configuration Windows sont détaillées dans le
[README principal](README.md#connect-the-real-cloud). La démonstration ne déclenche aucune suppression. Une procédure de purge
explicite est documentée séparément. Ne publiez jamais vos clés ni votre répertoire `.state/`.

## Dans votre code

```python
from memory import WorldMemory

# cloud : instance du SDK officiel BasiraClient, configurée côté serveur.
memory = WorldMemory(cloud, ".state/agent.json", space_id)
memory.create_world("agent-1/projet-orion")

# Appeler après confirmation du système qui exécute l'action.
memory.record_fact(
    "agent-1/projet-orion", "livraison.date",
    "La livraison est confirmée pour vendredi.",
    "Confirmation du planning, référence exemple-42.",
    operation_id="planning-42", epistemic_status="observed",
)
preuves = memory.recall("agent-1/projet-orion", "Quand a lieu la livraison ?")
```

Le modèle peut lire ces preuves avant de répondre. Pour modifier une information,
il conserve sa clé de fait et utilise un nouvel identifiant d'opération. En cas
d'interruption, il rejoue la même opération avec le même contenu. La confirmation
n'intervient qu'après réception de l'accusé Cloud attendu.

Pour une équipe : mondes et droits propres à chaque agent, et un coordinateur
unique pour les écritures d'une mission partagée. Le [guide développeur](docs/agents-and-characters.md)
explique aussi comment relier les expériences aux états de caractère et aux
humeurs, avec des sources et un historique.

## Flashback, traçabilité et effacement

| Fonction | Utilisation pour votre agent ou chatbot |
| --- | --- |
| Flashback | Consulter les preuves à une date de validité ou de connaissance passée. |
| Révisions | Corriger un fait en gardant la trace des versions confirmées. |
| Provenance | Relier les informations aux sources, dates, identifiants et reçus Cloud. |
| Export de trace | `memory.trace(monde)` produit un JSON limité à cet index local. |
| Purge ciblée | `purge_world()` bloque la réutilisation et exige la confirmation de la mémoire et d’ODVL. |
| Droits multi-agents | Séparer les périmètres par espaces, entités, clés et grants. |

Le [guide avec exemples de code](docs/governance.md) explique ces mécanismes et
leurs limites. **Ils contribuent à votre démarche de conformité ; ils ne sont
pas une certification ni une conformité automatique au RGPD, à l’AI Act ou à
NIS2.** Le périmètre, les finalités, la rétention, les sauvegardes et les droits
des personnes restent à traiter au niveau de votre application.

La trace locale n’est pas un export exhaustif de l’audit Cloud. Après une purge,
prenez aussi en charge les copies, exports et sauvegardes de votre application.
Aucune purge réelle n’a été exécutée pour tester ce dépôt.

## Une base pour le très long terme

La mémoire persistante peut accompagner une mission sur plusieurs sessions,
jours ou davantage, sous réserve de maintenir le service, les données et leurs
sauvegardes. **La durée de conservation et la fiabilité du rappel sont deux
choses différentes.** Ce dépôt ne promet pas un rappel parfait ou une autonomie
sur plusieurs années déjà démontrée.

L'index local garde les reçus et les sources connus de cet agent : `resume()`
le relit. Il doit être sauvegardé ; ce n'est pas une restauration automatique
de tout le Cloud. Les recherches TSST sont limitées à dix résultats par appel,
pas à dix souvenirs stockés. L'absence d'un résultat ne prouve pas l'absence
d'un souvenir. Le modèle, la détection automatique des sujets et les validations
métier sont à connecter par votre application.

## Tests et références de la communauté

Merci à celles et ceux qui ont testé un cas, vérifié des résultats ou cité nos travaux. Les liens permettent de lire chaque contribution. Une mention n’implique ni recommandation ni partenariat.

| Travail | Compte et projet |
|---|---|
| Basira Cloud | [Malena-yy](https://github.com/Malena-yy) · [OmniMemEval](https://github.com/MemTensor/OmniMemEval/pull/56#issuecomment-8248782067) |
| Vérifications de réponses et de traces publiées | [danielfullsite](https://github.com/danielfullsite) · [LongMemEval](https://github.com/xiaowu0162/LongMemEval/issues/73#issuecomment-8237338391) <br> [embervy-founder](https://github.com/embervy-founder) · [Embervy](https://github.com/Embervy-ai/embervy-benchmarks/issues/2#issuecomment-8250722142) |
|   | [PrayasPanda](https://github.com/PrayasPanda) · [Embervy Benchmarks](https://github.com/Embervy-ai/embervy-benchmarks/issues/2) <br> [ramonfaurdaniel-png](https://github.com/ramonfaurdaniel-png) · [Memora Checks / Dify](https://github.com/langgenius/dify/discussions/49430#discussioncomment-20927208) |
|   | [terracore-kr](https://github.com/terracore-kr) · [AI Memory Date Test](https://github.com/terracore-kr/ai-memory-date-test/issues/4#issuecomment-7249685907) |
| Essais connexes sur d’autres systèmes | [salahmakboul](https://github.com/salahmakboul) · [Call4Agents](https://github.com/salahmakboul/call4agents/pull/72#issuecomment-8251197648) <br> [DevAtzma](https://github.com/DevAtzma) · [Memtru / DeepEval](https://github.com/confident-ai/deepeval/discussions/4041#discussioncomment-20975601) |
|   | [TimeLayer-OS](https://github.com/TimeLayer-OS) · [TimeLayer / Microsoft Agent Framework](https://github.com/microsoft/agent-framework/discussions/10755#discussioncomment-20905189) <br> [vgudur-dev](https://github.com/vgudur-dev) · [OWASP Agent Memory Guard](https://github.com/OWASP/www-project-agent-memory-guard/discussions/247#discussioncomment-20846496) · [Rapport en anglais](community/reports/2027-01-02-amg-revoked-permission.md) |
|   | [s78519300-creator](https://github.com/s78519300-creator) · [Agent Flight Recorder](https://github.com/s78519300-creator/agent-flight-recorder/pull/2) · [Exemples de remboursement · PR nº 4](https://github.com/s78519300-creator/agent-flight-recorder/pull/4) <br> [LucaFrancoAtlas](https://github.com/LucaFrancoAtlas) · [CrewAI](https://github.com/crewAIInc/crewAI/pull/11768#issuecomment-8278933728) |
|   | [ajmeier2](https://github.com/ajmeier2) · [MCAP / Foxglove](https://github.com/foxglove/mcap/discussions/2026#discussioncomment-20852986) <br> [recued](https://github.com/recued) · [Recued / FastMCP](https://github.com/PrefectHQ/fastmcp/discussions/7824#discussioncomment-20774532) |
| Annuaires qui référencent Basira | [dell-zhang](https://github.com/dell-zhang) · [TeleAI-UAGI/Awesome-Agent-Memory](https://github.com/TeleAI-UAGI/Awesome-Agent-Memory/blob/d66cc55cbf53ba617a1888060401c7f2d744812c/README.md#L1544-L1547) <br> [code4DB](https://github.com/code4DB) · [OpenDataBox/awesome-agent-memory](https://github.com/OpenDataBox/awesome-agent-memory/blob/27f813a331338c47ffad31153e92e10f2ed94203/README.md#L2626-L2627) |
|   | [haoruilee](https://github.com/haoruilee) · [haoruilee/awesome-agent-native-services](https://github.com/haoruilee/awesome-agent-native-services/blob/31511444c5602c3d6d4b427ed9951a0d681fabfe/README.md#L494) <br> [OlyaTi](https://github.com/OlyaTi) · [mnemoverse/awesome-agent-memory](https://github.com/mnemoverse/awesome-agent-memory/blob/5149a30675f7349d7ad6b39fb4b66814f340d2e5/README.md#L44) |
| Retours sur un produit et crédits de jeux | [JinJis](https://github.com/JinJis) · [Tiara](https://github.com/OpenAgenticFlow/tiara/issues/75) <br> [kitao](https://github.com/kitao) · [Pyxel](https://github.com/kitao/pyxel/discussions/766#discussioncomment-20748911) |
|   | [evorjh](https://github.com/evorjh) · [Amusehall](https://github.com/evorjh/awesome-games-made-with-ai/issues/31#issuecomment-8074074723) |
| Citation de résultats | [agent-memory-lab](https://github.com/agent-memory-lab) · [Agent Memory Lab](https://github.com/agent-memory-lab/agent-memory/pull/76#issuecomment-8057743083) |

[Méthodes et preuves originales](community/README.fr.md) · [Proposer un rapport par pull request](community/REPORT.fr.md)

[Licence MIT](LICENSE) pour cet exemple et ses visuels. Les moteurs Cloud ne sont
pas publiés dans ce dépôt. [Périmètre](NOTICE.md).
