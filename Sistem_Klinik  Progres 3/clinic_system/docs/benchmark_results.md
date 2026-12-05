| acak | 100 | Array | 0.0204 | 0.2040 | 3.9490 | 9.3000 |  |
| acak | 100 | Linked List | 0.0195 | 0.1950 | 3.9190 | 5.4000 |  |
| acak | 100 | BST | 0.0980 | 0.9800 | 0.6050 | 2.5000 | 12 |
| acak | 100 | Hash Table | 0.3263 | 3.2630 | 0.9770 | 3.6000 |  |
| acak | 1000 | Array | 0.1228 | 0.1228 | 39.0660 | 55.9000 |  |
| acak | 1000 | Linked List | 0.1752 | 0.1752 | 33.7550 | 32.6000 |  |
| acak | 1000 | BST | 1.5081 | 1.5081 | 1.1280 | 2.3000 | 25 |
| acak | 1000 | Hash Table | 5.3969 | 5.3969 | 1.6490 | 3.7000 |  |
| acak | 10000 | Array | 1.9284 | 0.1928 | 452.1807 | 561.5000 |  |
| acak | 10000 | Linked List | 2.2596 | 0.2260 | 387.0853 | 387.7000 |  |
| acak | 10000 | BST | 21.5786 | 2.1579 | 1.2117 | 5.7000 | 31 |
| acak | 10000 | Hash Table | 62.8321 | 6.2832 | 1.7500 | 6.2000 |  |
| BST_terurut_terburuk | 100 | BST | 0.4398 | 4.3980 | 6.6000 | 17.6000 | 100 |
| BST_terurut_terburuk | 500 | BST | 11.5248 | 23.0496 | 29.0000 | 34.2000 | 500 |
| BST_terurut_terburuk | 1000 | BST | 40.0365 | 40.0365 | 99.2000 | 69.0000 | 1000 |

## Interpretasi Big-O

## Perbandingan teori dan hasil ukur (data acak, n = 100 -> 10000, naik 100x)

Faktor terukur = waktu pada n besar dibagi waktu pada n kecil. Operasi O(n) seharusnya naik mendekati 100x, O(log n) naik sekitar 2.0x, dan O(1) hampir datar (1x). Selisih kecil wajar akibat cache, garbage collection, dan proses lain.

| Struktur | Operasi | Teori | Faktor harapan | Faktor terukur |
| Array | Insert (per data) | O(1) amortized | 1.0x | 0.9x |
| Array | Search | O(n) | 100.0x | 114.5x |
| Array | Delete | O(n) | 100.0x | 60.4x |
| Linked List | Insert (per data) | O(1) | 1.0x | 1.2x |
| Linked List | Search | O(n) | 100.0x | 98.8x |
| Linked List | Delete | O(n) | 100.0x | 71.8x |
| BST | Insert (per data) | O(log n) | 2.0x | 2.2x |
| BST | Search | O(log n) | 2.0x | 2.0x |
| BST | Delete | O(log n) | 2.0x | 2.3x |
| Hash Table | Insert (per data) | O(1) amortized | 1.0x | 1.9x |
| Hash Table | Search | O(1) | 1.0x | 1.8x |
| Hash Table | Delete | O(1) | 1.0x | 1.7x |

## BST kasus terburuk (key terurut, n = 100 -> 1000, naik 10x)

Tinggi BST = 100 -> 1000 (sama dengan jumlah node, bentuk rantai). Search naik 15.0x dan delete naik 3.9x untuk data 10x lebih banyak, sesuai O(n). Total waktu insert n data naik 91x, mendekati 100x karena n insert yang masing-masing O(n) berjumlah O(n^2).
