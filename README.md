# simplify-documentation

Un skill Claude Code qui reprend la documentation existante d'un projet et la confronte au code.

Deux traitements, selon le destinataire du fichier :

- **fichiers agent** (`CLAUDE.md`, `AGENTS.md`, `.cursorrules`) — réduits au strict nécessaire. Tout ce que l'agent peut déduire en lisant le code disparaît ; ne restent que les conventions, les pièges et les interdits avec leur raison.
- **fichiers humains** (`README.md`, `docs/**`) — reformulés plus simplement, condensés, illustrés d'un schéma Mermaid quand ça clarifie, et vérifiés commande par commande.

Le skill confronte la documentation au code et présente ses constats. Une demande de vérification s’arrête au rapport. En session interactive, il attend ton accord avant de réécrire un fichier. Pour les exécutions non interactives, les règles de la phase 4 de [SKILL.md](SKILL.md) s’appliquent.

## Utilisation

```bash
/simplify-documentation
```

Le skill liste les fichiers de doc du dépôt courant et demande lesquels traiter. Tu peux aussi le viser directement : « simplifie le CLAUDE.md », « le README est obsolète depuis le refacto ».

## Installation

```bash
ln -s "$PWD" ~/.claude/skills/simplify-documentation
```

## Contenu

| Fichier | Rôle |
|---|---|
| [SKILL.md](SKILL.md) | le workflow en 5 phases et les garde-fous |
| [references/agent-docs.md](references/agent-docs.md) | quoi couper, quoi garder dans un fichier agent |
| [references/human-docs.md](references/human-docs.md) | réécriture, structure, et patrons Mermaid |
| [references/verification.md](references/verification.md) | où vérifier chaque type d'affirmation dans le code |
| [references/consolidation.md](references/consolidation.md) | comparer les consignes de plusieurs assistants et conserver les règles propres à chacun |
| [evals/README.md](evals/README.md) | lancer les contrôles et noter les quatre cas sur les deux projets d’exemple |
