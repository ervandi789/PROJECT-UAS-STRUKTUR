# Hasil pengukuran waktu struktur data

Waktu dalam mikrodetik (us) per operasi, kecuali insert total dalam milidetik (ms). Nilai adalah median dari beberapa ulangan.

| Kasus | Data | Struktur | Insert total (ms) | Insert per data (us) | Search (us) | Delete (us) | Tinggi BST |
|---|---:|---|---:|---:|---:|---:|---:|
| acak | 100 | Array | 0.0180 | 0.1795 | 3.4687 | 7.0810 |  |
| acak | 100 | Linked List | 0.0141 | 0.1414 | 3.1838 | 4.2460 |  |
| acak | 100 | BST | 0.1135 | 1.1348 | 0.5318 | 2.4420 | 12 |
| acak | 100 | Hash Table | 0.3279 | 3.2787 | 0.6595 | 5.4940 |  |
| acak | 1000 | Array | 0.1724 | 0.1724 | 30.6424 | 48.9450 |  |
| acak | 1000 | Linked List | 0.1934 | 0.1934 | 38.6561 | 39.0970 |  |
| acak | 1000 | BST | 1.8187 | 1.8187 | 1.2343 | 4.0660 | 25 |
| acak | 1000 | Hash Table | 6.5138 | 6.5138 | 2.1368 | 4.9980 |  |
| acak | 10000 | Array | 2.3885 | 0.2389 | 337.0185 | 445.6270 |  |
| acak | 10000 | Linked List | 2.1041 | 0.2104 | 292.5380 | 362.2490 |  |
| acak | 10000 | BST | 16.2228 | 1.6223 | 1.0622 | 5.6150 | 31 |
| acak | 10000 | Hash Table | 29.2425 | 2.9243 | 2.6712 | 6.1730 |  |
| BST_terurut_terburuk | 100 | BST | 0.3313 | 3.3133 | 5.1700 | 6.5670 | 100 |
| BST_terurut_terburuk | 500 | BST | 8.5111 | 17.0222 | 19.9720 | 26.2640 | 500 |
| BST_terurut_terburuk | 1000 | BST | 34.5475 | 34.5475 | 45.7370 | 56.3930 | 1000 |

## Perbandingan teori dan hasil ukur (data acak, n = 100 -> 10000, naik 100x)

Faktor terukur = waktu pada n besar dibagi waktu pada n kecil. Operasi O(n) seharusnya naik mendekati 100x, O(log n) naik sekitar 2.0x, dan O(1) hampir datar (1x). Selisih kecil wajar akibat cache, garbage collection, dan proses lain.

| Struktur | Operasi | Teori | Faktor harapan | Faktor terukur |
|---|---|---|---:|---:|
| Array | Insert (per data) | O(1) amortized | 1.0x | 1.3x |
| Array | Search | O(n) | 100.0x | 97.2x |
| Array | Delete | O(n) | 100.0x | 62.9x |
| Linked List | Insert (per data) | O(1) | 1.0x | 1.5x |
| Linked List | Search | O(n) | 100.0x | 91.9x |
| Linked List | Delete | O(n) | 100.0x | 85.3x |
| BST | Insert (per data) | O(log n) | 2.0x | 1.4x |
| BST | Search | O(log n) | 2.0x | 2.0x |
| BST | Delete | O(log n) | 2.0x | 2.3x |
| Hash Table | Insert (per data) | O(1) amortized | 1.0x | 0.9x |
| Hash Table | Search | O(1) | 1.0x | 4.1x |
| Hash Table | Delete | O(1) | 1.0x | 1.1x |

## BST kasus terburuk (key terurut, n = 100 -> 1000, naik 10x)

Tinggi BST = 100 -> 1000 (sama dengan jumlah node, bentuk rantai). Search naik 8.8x dan delete naik 8.6x untuk data 10x lebih banyak, sesuai O(n). Total waktu insert n data naik 104x, mendekati 100x karena n insert yang masing-masing O(n) berjumlah O(n^2).
