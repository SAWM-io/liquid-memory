# Tests et références de la communauté

[English](README.md) · [Proposer un rapport par pull request](REPORT.fr.md) · [Guide de contribution](../CONTRIBUTING.md)

Merci à celles et ceux qui ont testé un cas, vérifié des résultats ou cité nos travaux. Les liens permettent de lire chaque contribution. Une mention n’implique ni recommandation ni partenariat.

## Un autre modèle retrouve-t-il le bon quai ?

Claude a corrigé une livraison du quai B83 au quai T57. DeepSeek a retrouvé T57, puis B83 sur demande de la première consigne et de nouveau T57 pour la livraison actuelle. SAWM a inversé les rôles sur une autre commande fictive.

La démo rejoue les traces de SAWM du 31 décembre 2026. Les 12 contrôles terminés ont réussi. Le protocole décrit une lecture interrompue puis reprise. Téléchargez le fichier HTML et ouvrez-le localement. La relecture fonctionne sans clé et sans connexion.

[Télécharger la démo hors ligne](https://github.com/SAWM-io/liquid-memory/raw/refs/heads/main/community/dock-replay.html) · [SHA-256](SHA256SUMS.txt) · [Traces et protocole complet](https://github.com/SAWM-io/basira-cross-model-memory-test/blob/404f472d789f8db48f1fc161ce3b18f4ba219177/LISEZMOI.md)

## Basira Cloud

Le résultat concerne uniquement le contrôle à deux utilisateurs. L’examen de l’adaptateur est distinct.

| Compte | Projet et source | Contribution |
|---|---|---|
| [Malena-yy](https://github.com/Malena-yy) | [OmniMemEval](https://github.com/MemTensor/OmniMemEval/pull/56#issuecomment-8248782067) | A retrouvé les sept valeurs attendues dans un nouvel espace Basira Cloud. B a conservé son accès après la modification puis la suppression de la donnée de A. [Contrôle séparé du SDK 1.3.3 hors ligne](https://github.com/MemTensor/OmniMemEval/pull/56#issuecomment-8270436750). |

### Essai de SAWM sur les autorisations

[Rapport et preuves](reports/2027-01-02-basira-grant-replay.md) · L’API a restitué la trace attendue 12 fois sur 12. Après révocation simulée, le contrôle local a empêché les six nouvelles lectures du dossier fictif. La clé API est restée active.

## Vérifications de réponses et de traces publiées

Ces vérifications utilisent les fichiers publiés, sans nouvelle exécution sur le Cloud.

| Compte | Projet et source | Contribution |
|---|---|---|
| [danielfullsite](https://github.com/danielfullsite) | [LongMemEval](https://github.com/xiaowu0162/LongMemEval/issues/73#issuecomment-8237338391) | Sur 500 réponses conservées à l’identique, un verdict de GPT-4o a changé entre deux évaluations. [Recomptage](reports/2027-01-01-longmemeval-repeat-verdict.md). |
| [embervy-founder](https://github.com/embervy-founder) | [Embervy](https://github.com/Embervy-ai/embervy-benchmarks/issues/2#issuecomment-8250722142) | A recalculé l’accord entre juges et [publié le comparatif](https://github.com/Embervy-ai/embervy-benchmarks/blob/0227144d0c81648980a3439fdb8a797f0f301958/README.md#L96-L104) des réponses enregistrées, dont celles de Basira. [Comparaison des trois juges](reports/2027-01-01-longmemeval-three-judge-recount.md). |
| [PrayasPanda](https://github.com/PrayasPanda) | [Embervy Benchmarks](https://github.com/Embervy-ai/embervy-benchmarks/issues/2) | Comparaison de trois juges sur 500 réponses de Basira publiées. Quatre verdicts partagés. |
| [ramonfaurdaniel-png](https://github.com/ramonfaurdaniel-png) | [Memora Checks / Dify](https://github.com/langgenius/dify/discussions/49430#discussioncomment-20927208) | Relecture de deux fichiers avec Memora Checks. Une ancienne version injectée au troisième rang déclenche un blocage à k=3. [Reproduction](reports/2027-01-01-memora-revision-cutoff.md). |
| [terracore-kr](https://github.com/terracore-kr) | [AI Memory Date Test](https://github.com/terracore-kr/ai-memory-date-test/issues/4#issuecomment-7249685907) | Nouvelle notation des réponses déposées par SAWM. Le [tableau du projet](https://github.com/terracore-kr/ai-memory-date-test/blob/2ec4527e94f5308e5f915fecfffd34d161eeab91/README.md#L24-L31) indique 339/360. |

## Essais connexes sur d’autres systèmes

Ces auteurs ont essayé des scénarios connexes sur leurs propres logiciels. Les liens renvoient aux échanges sur les systèmes testés.

| Compte | Projet et source | Contribution |
|---|---|---|
| [salahmakboul](https://github.com/salahmakboul) | [Call4Agents](https://github.com/salahmakboul/call4agents/pull/72#issuecomment-8251197648) | Sept scénarios d’autorisation, témoins compris, sur Linux, macOS et Windows. Les 420 simulations concordent. [Crédit du test partagé](https://github.com/salahmakboul/call4agents/blob/0ba65a0d783c7f08a4d20a9586577131b6aea281/README.md#L145) · [Résultats](https://github.com/salahmakboul/call4agents/pull/75) · [Protocole et 420 essais](reports/2027-01-02-withdrawn-approval.md). |
| [DevAtzma](https://github.com/DevAtzma) | [Memtru / DeepEval](https://github.com/confident-ai/deepeval/discussions/4041#discussioncomment-20975601) | Deux ordres de suppression testés sur Memtru 0.1.11, avec une méthode pour détecter un simple écho de la requête. |
| [TimeLayer-OS](https://github.com/TimeLayer-OS) | [TimeLayer / Microsoft Agent Framework](https://github.com/microsoft/agent-framework/discussions/10755#discussioncomment-20905189) | Comparaison hors ligne du PDF Q-042 original et d’une copie régénérée avec le même reçu. Seul l’original concorde. |
| [vgudur-dev](https://github.com/vgudur-dev) | [OWASP Agent Memory Guard](https://github.com/OWASP/www-project-agent-memory-guard/discussions/247#discussioncomment-20846496) | Treize contrôles locaux sur la version 0.4.0, portant sur les droits révoqués et les preuves historiques. [Rapport en anglais](reports/2027-01-02-amg-revoked-permission.md). |
| [s78519300-creator](https://github.com/s78519300-creator) | [Agent Flight Recorder](https://github.com/s78519300-creator/agent-flight-recorder/pull/2) | Cinq des six erreurs sur les remboursements simulés de SAWM ont été corrigées. Le [journal des versions](https://github.com/s78519300-creator/agent-flight-recorder/blob/4de6c014a7f97e2193f94da345ccca6208de2b60/CHANGELOG.md#L3-L18) crédite l’équipe Basira. Les [deux exemples de la PR nº 4](https://github.com/s78519300-creator/agent-flight-recorder/pull/4) illustrent la différence. Depuis la version 0.3.0, l’audit détecte un remboursement après un retrait d’accord. Il accepte encore à tort un « oui » qui confirme une adresse. |
| [LucaFrancoAtlas](https://github.com/LucaFrancoAtlas) | [CrewAI](https://github.com/crewAIInc/crewAI/pull/11768#issuecomment-8278933728) | Reproduction du doublon après perte de confirmation et test de la reprise du même traitement. Un nouveau traitement peut encore produire un doublon. [Reprise ou nouveau traitement : résultats et script, en anglais](reports/2027-01-01-crewai-retry-boundary.md). |
| [ajmeier2](https://github.com/ajmeier2) | [MCAP / Foxglove](https://github.com/foxglove/mcap/discussions/2026#discussioncomment-20852986) | Deux interruptions simulées sur cinq messages. Le même code de sortie a donné quatre puis cinq messages récupérés. Vérification de la source de la dernière observation. |
| [recued](https://github.com/recued) | [Recued / FastMCP](https://github.com/PrefectHQ/fastmcp/discussions/7824#discussioncomment-20774532) | Sur le serveur MCP de Recued, la liste est passée de trois à quatre puis à trois outils. Seul le remplacement de la liste complète a retiré l’outil devenu obsolète. [Relecture hors ligne](reports/2027-01-01-stale-mcp-tool.md). |

## Annuaires qui référencent Basira

| Compte | Projet et source | Contribution |
|---|---|---|
| [dell-zhang](https://github.com/dell-zhang) | [TeleAI-UAGI/Awesome-Agent-Memory](https://github.com/TeleAI-UAGI/Awesome-Agent-Memory/blob/d66cc55cbf53ba617a1888060401c7f2d744812c/README.md#L1544-L1547) | Fiche Basira Memory dans la rubrique Closed-Source. [Vérification documentaire](https://github.com/TeleAI-UAGI/Awesome-Agent-Memory/pull/333#issuecomment-8234524135) et ajout manuel. |
| [code4DB](https://github.com/code4DB) | [OpenDataBox/awesome-agent-memory](https://github.com/OpenDataBox/awesome-agent-memory/blob/27f813a331338c47ffad31153e92e10f2ed94203/README.md#L2626-L2627) | Fiche en section 4, avec un lien vers l’évaluation MemoryAgentBench de SAWM. |
| [haoruilee](https://github.com/haoruilee) | [haoruilee/awesome-agent-native-services](https://github.com/haoruilee/awesome-agent-native-services/blob/31511444c5602c3d6d4b427ed9951a0d681fabfe/README.md#L494) | Fiche dans Memory & State Services avec mention de la configuration initiale par un opérateur. |
| [OlyaTi](https://github.com/OlyaTi) | [mnemoverse/awesome-agent-memory](https://github.com/mnemoverse/awesome-agent-memory/blob/5149a30675f7349d7ad6b39fb4b66814f340d2e5/README.md#L44) | Fiche SAWM & Basira dans les services de mémoire gérés. |

## Retours sur un produit et crédits de jeux

| Compte | Projet et source | Contribution |
|---|---|---|
| [JinJis](https://github.com/JinJis) | [Tiara](https://github.com/OpenAgenticFlow/tiara/issues/75) | A cité le retour de sawm.basira sur la reprise d’une session depuis un téléphone. [Modification intégrée](https://github.com/OpenAgenticFlow/tiara/pull/87). |
| [kitao](https://github.com/kitao) | [Pyxel](https://github.com/kitao/pyxel/discussions/766#discussioncomment-20748911) | A mis à jour le crédit SAWM / Basira pour *The Last Fitting*, entrée 245 de la galerie. |
| [evorjh](https://github.com/evorjh) | [Amusehall](https://github.com/evorjh/awesome-games-made-with-ai/issues/31#issuecomment-8074074723) | A publié *Velours Noir*, le jeu de SAWM avec mémoire Basira facultative, dans l’édition 9. |

## Citation de résultats

| Compte | Projet et source | Contribution |
|---|---|---|
| [agent-memory-lab](https://github.com/agent-memory-lab) | [Agent Memory Lab](https://github.com/agent-memory-lab/agent-memory/pull/76#issuecomment-8057743083) | A cité les résultats LongMemEval déclarés par SAWM en précisant que le protocole restait à vérifier. |

## Contrôle automatisé

| Compte | Projet et source | Contribution |
|---|---|---|
| [cognition-engines-nous-agent](https://github.com/cognition-engines-nous-agent) | [tfatykhov/awesome-agent-memory](https://github.com/tfatykhov/awesome-agent-memory/issues/82#issuecomment-8257567008) | Le compte automatisé a indiqué que le test hors ligne de reprise d’écriture avait réussi. L’annuaire a décliné la demande à ce stade. |

## Ajouter ou corriger une fiche

Utilisez le [modèle](REPORT.fr.md) pour ajouter un rapport dans [reports](reports/README.md) ou corrigez une fiche par pull request. Les échecs et les résultats non concluants sont les bienvenus. Vous choisissez votre attribution. Pour corriger ou retirer une fiche, vous pouvez aussi écrire à contact@sawm.io.
