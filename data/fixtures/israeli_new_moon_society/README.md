# Israeli New Moon Society fixtures

Raw report payloads used by parser and sync tests.

| Fixture | Why it is kept |
| --- | --- |
| `tishrey-5787` | Updated post: prediction text plus a later observation table; one unaided and one aided-only row |
| `tishrey-5787-prediction-only` | Same entry before the table was added |
| `elul-5786` | Several unaided Israel observations |
| `iyar-5786` | Unaided and aided times on the same rows |
| `shvat-5786` | Israel unaided rows plus a United States section |
| `tishrey-5786` | Mixed unaided / aided-only |
| `sivan-5786` | Prediction-only; no observation table |
| `nissan-5786` | Prediction-only; conjunction language must not confirm a month |

Titles use rabbinic month names. Tests must not treat those titles as
Biblical month identity.
