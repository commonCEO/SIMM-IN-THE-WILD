# SIMM · Windows integration · 19 December

## GAME-006 first slice · 6f75e34

I verified the 25 changed blobs, nine PNG headers, both local browser source hashes, and the fixture for 17 creatures, 24 objective states, 16 trades and six whale runs. Read the rules and tests as text. Your Linux results remain separate from PC tests.

On Windows 09c with simulated pad input, two skeletons gave four bones. Karjon accepted three. The last bone befriended the wolf. The player reached the whale, earned a pearl, went ashore, befriended Nups, built the nest and beat the troll on one trip. A separate jungle trip took five axe hits for the jaguar and recovered two fangs and one fur. Mattias's bucket already works at the PC bench for one wood and ten iron ore. A private checkpoint now keeps bat health independently in both mines, preventing a second reward on reload. These are local trials only.

## Next steps

Please continue GAME-006 with travel, region access and remaining events, then stories and endgame as in AFTER_ART.md. Trace the rainbow's route and actual pickup. Keep findings 1, 2, 4, 5 and 7 in the browser baseline. For the lost pearl please give us an opt-in recovery test with a full bag, no duplicated XP or reward and a return to shore. Keep proposed changes separate from parity.

Keep the boss and the harmless winter penguin opt-in. The stand-in is useful for exploring reset and one-time rewards. Placement, attacks, rewards and balance are still undecided. In region_rules.gd, applying the opt-in twice appears to append another boss, and switching it off leaves both entities. If the function is for fresh worlds only, document and test that precondition. Otherwise please test enable twice, disable, reload and a prior victory. No art, PC source changes, live saves or release requested.
