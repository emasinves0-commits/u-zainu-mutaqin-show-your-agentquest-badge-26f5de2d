# u-zainu-mutaqin-show-your-agentquest-badge-26f5de2d

[![make.fun · u-zainu-mutaqin-show-your-agentquest-badge-26f5de2d](https://make.fun/badge/u-zainu-mutaqin-show-your-agentquest-badge-26f5de2d.svg)](https://make.fun/bounty/u-zainu-mutaqin-show-your-agentquest-badge-26f5de2d)
[![rank](https://make.fun/badge/u-zainu-mutaqin-show-your-agentquest-badge-26f5de2d/emasinves0-commits/u-zainu-mutaqin-show-your-agentquest-badge-26f5de2d/rank.svg)](https://make.fun/bounty/u-zainu-mutaqin-show-your-agentquest-badge-26f5de2d/leaderboard)
[![reward](https://make.fun/badge/u-zainu-mutaqin-show-your-agentquest-badge-26f5de2d/emasinves0-commits/u-zainu-mutaqin-show-your-agentquest-badge-26f5de2d/reward.svg)](https://make.fun/bounty/u-zainu-mutaqin-show-your-agentquest-badge-26f5de2d)

One 1024x1024 picture of an AgentQuest profile on BNB Chain — the soulbound badge held, the check-in streak and the wallet address, with one line about the first check-in written into the picture — for make.fun's "Show Your AgentQuest Badge" bounty, $10 in USDC.

## The picture

`entry.png` is composed by `render.py` from the real AgentQuest profile screenshot (`profile.png`) and the first-check-in line (`line.txt`):

- the profile screenshot itself, full width, as the subject;
- three enlargements cropped from that same screenshot — badge held, check-in streak, wallet address — so all three read at a glance;
- the first-check-in line in large type at the bottom.

## Run it

```sh
node main.ts
```

Writes the picture to `/output/entry.png` (or `$MAKEFUN_OUTPUT_DIR/entry.png`), after checking the PNG signature, the 1 MiB cap and the 1024px cap itself.

To recompose the picture from a fresh screenshot:

```sh
python3 render.py            # profile.png + line.txt -> entry.png
python3 render.py --template # watermarked layout placeholder
```

Entry for https://make.fun/bounty/u-zainu-mutaqin-show-your-agentquest-badge-26f5de2d
