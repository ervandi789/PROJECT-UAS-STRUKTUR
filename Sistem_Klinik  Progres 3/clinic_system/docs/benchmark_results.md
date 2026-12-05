| acak | 100 | Array | 0.0146 | 0.1460 | 3.9520 | 7.0000 |  |
| acak | 100 | Linked List | 0.0176 | 0.1760 | 3.6700 | 4.1000 |  |
| acak | 100 | BST | 0.0955 | 0.9550 | 0.6440 | 1.5000 | 12 |
| acak | 100 | Hash Table | 0.3275 | 3.2750 | 0.9490 | 2.1000 |  |
| acak | 1000 | Array | 0.1170 | 0.1170 | 36.4913 | 56.2000 |  |
| acak | 1000 | Linked List | 0.1768 | 0.1768 | 35.8577 | 39.0000 |  |
| acak | 1000 | BST | 1.4665 | 1.4665 | 0.9940 | 1.5000 | 25 |
| acak | 1000 | Hash Table | 5.4196 | 5.4196 | 1.6403 | 4.4000 |  |
| acak | 10000 | Array | 1.6462 | 0.1646 | 342.6560 | 561.8000 |  |
| acak | 10000 | Linked List | 2.5805 | 0.2581 | 437.2367 | 357.4000 |  |
| acak | 10000 | BST | 24.6950 | 2.4695 | 1.5030 | 4.7000 | 31 |
| acak | 10000 | Hash Table | 34.9035 | 3.4903 | 1.6937 | 4.9000 |  |
| BST_terurut_terburuk | 100 | BST | 0.4851 | 4.8510 | 8.1000 | 9.5000 | 100 |
| BST_terurut_terburuk | 500 | BST | 10.0627 | 20.1254 | 29.1000 | 33.6000 | 500 |
| BST_terurut_terburuk | 1000 | BST | 40.5388 | 40.5388 | 164.3000 | 82.7000 | 1000 |

## Interpretasi Big-O


## Perbandingan teori dan hasil ukur (data acak, n = 100 -> 10000, naik 100x)

Faktor terukur = waktu pada n besar dibagi waktu pada n kecil. Operasi O(n) seharusnya naik mendekati 100x, O(log n) naik sekitar 2.0x, dan O(1) hampir datar (1x). Selisih kecil wajar akibat cache, garbage collection, dan proses lain.

| Struktur | Operasi | Teori | Faktor harapan | Faktor terukur |
|---|---|---|---:|---:|
| Array | Insert (per data) | O(1) amortized | 1.0x | 1.1x |
| Array | Search | O(n) | 100.0x | 86.7x |
| Array | Delete | O(n) | 100.0x | 80.3x |
| Linked List | Insert (per data) | O(1) | 1.0x | 1.5x |
| Linked List | Search | O(n) | 100.0x | 119.1x |
| Linked List | Delete | O(n) | 100.0x | 87.2x |
| BST | Insert (per data) | O(log n) | 2.0x | 2.6x |
| BST | Search | O(log n) | 2.0x | 2.3x |
| BST | Delete | O(log n) | 2.0x | 3.1x |
| Hash Table | Insert (per data) | O(1) amortized | 1.0x | 1.1x |
| Hash Table | Search | O(1) | 1.0x | 1.8x |
| Hash Table | Delete | O(1) | 1.0x | 2.3x |

## BST kasus terburuk (key terurut, n = 100 -> 1000, naik 10x)

Tinggi BST = 100 -> 1000 (sama dengan jumlah node, bentuk rantai). Search naik 20.3x dan delete naik 8.7x untuk data 10x lebih banyak, sesuai O(n). Total waktu insert n data naik 84x, mendekati 100x karena n insert yang masing-masing O(n) berjumlah O(n^2).
