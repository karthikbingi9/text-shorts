# Keep a V3 studio working

1. Back up private inputs, runs and the ledger outside the checkout. Do not add them to Git. Keep the existing branch and switch to the V4 branch in a separate worktree if desired. Install dependencies as shown in the README.
2. Continue a classic run with its original nine pages, 60 fps, 60–90 s duration and three named slots. Keep the ten numbered prompts and classic validator together. New classic renders record source hashes for QC. Older timelines without those hashes still use their timing checks.
3. Create V4 batches in fresh folders. Do not rename V3 files or convert timelines in place. The V4 reader accepts the classic id and keys format plus optional half-open gameplay intervals. V3 still uses its audit and explicit history merge. Avoid concurrent manual changes while the runner holds the ledger lock.
4. For a clean studio, the first V4 run creates the ledger. For a move, preserve the entire existing runs directory and relative source paths. A delivery ZIP alone is a viewing copy. It lacks working audio and state. Never replace a newer ledger with a stale snapshot.
5. Roll back code by using the earlier worktree. Keep the newer history and backups intact. Review any entries added since the switch before a classic audit.

The new CLI uses Linux file locking. Linux or WSL with a filesystem supporting hard links is recommended. Existing classic calls remain available. The [V4 guide](../SHORTS_FACTORY_V4.md) covers profiles and [the schema](outputs.md) explains review.
