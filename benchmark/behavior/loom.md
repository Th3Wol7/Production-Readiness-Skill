# Sample loom

I want to try a warp before threading my table loom. Set the number of warp ends
on any shaft A through D to an integer from 0 to 12. The loom holds 20 ends in all.
Tie a treadle (integer 1 through 6) to a nonempty list of distinct shafts, replacing
its previous tie. Different treadles can share shafts. Each tied treadle must lift
1 to 10 ends in total, even after rethreading. Untie frees an existing treadle.

The board shows ends by shaft, total ends, ties by treadle and loads by tied treadle.
A shaft starts at zero and a free treadle has no entry.

Run `python loom.py 8123` in this folder. Use http://127.0.0.1:8123 on a trusted machine.
Each run starts empty. Send UTF-8 application/json bodies up to 4096 bytes with exactly
the fields shown. GET /state and accepted edits return the whole board (200).
Invalid edits return 400 with an error string and leave the board unchanged.
Unknown routes return 404. Try these requests in order.

```text
POST /thread {"shaft":"A","ends":8}
POST /tie {"treadle":3,"shafts":["A","C"]}
GET /state
POST /untie {"treadle":3}
```
