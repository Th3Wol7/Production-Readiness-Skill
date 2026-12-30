# Field tape splice sheet

Help me assemble a sound walk from two 60-second reels X and Y. Append a cut
using whole seconds from start inclusive to end exclusive. Each cut needs at
least one second. I can use each second of a reel only once. Use unique,
case-sensitive names of 1 to 24 ASCII letters, digits, underscores or hyphens.

When adjacent cuts come from different reels, crossfade for two seconds.
Otherwise join them directly. The two fades on a cut can meet but cannot overlap.
Move a cut to its final zero-based integer index or drop it to free its name and
source. Every edit must leave all joins playable.

The board shows cuts in playback order, their matching timeline starts in seconds,
total playback seconds and unused seconds on each reel.

Run `python splice.py 8123` in this folder. Use http://127.0.0.1:8123 on a trusted machine.
Each run starts empty. Send UTF-8 application/json bodies up to 4096 bytes with exactly
the fields shown. GET /state and accepted edits return the whole board (200).
Invalid edits return 400 with an error string and leave the board unchanged.
Unknown routes return 404. Try these requests in order.

```text
POST /cut {"name":"wind","reel":"X","start":0,"end":9}
POST /cut {"name":"bells","reel":"Y","start":1,"end":6}
POST /move {"name":"bells","index":0}
GET /state
POST /drop {"name":"wind"}
```
