# PRNG State Cloning Exploit

## Analisis
Aplikasi *casino* menggunakan modul `random` bawaan Python untuk menentukan hasil permainan (*roulette* dan *slots*). Meskipun _seed_ awal dihasilkan menggunakan sumber yang aman (`secrets.randbits(256)`), algoritma Mersenne Twister itu sendiri **tidak dirancang untuk keperluan kriptografi yang aman (Not Cryptographically Secure)**.

Aplikasi tersebut membocorkan output acak secara langsung melalui nilai `ticket id` 32-bit di setiap putaran. Dengan mengumpulkan **624 output berurutan**, penyerang dapat melakukan operasi matematika *untempering* untuk merekonstruksi (cloning) *internal state* dari PRNG tersebut. Setelah *state* berhasil di-*clone*, penyerang dapat memprediksi semua angka acak yang akan keluar di masa depan dengan tingkat akurasi 100%.

## Attack Chain
1. **Collect Outputs:** Skrip terhubung ke server dan memainkan *slots* berulang kali dengan taruhan minimum (1 credit) untuk mengumpulkan 624 buah `ticket id`.
2. **Untemper & Clone:** Skrip melakukan pembalikan (*reverse*) terhadap operasi *bit-shifting* (untemper) dari ke-624 output tersebut untuk mendapatkan array *state* MT19937, lalu memasukkannya ke objek `random.Random` lokal.
3. **Predict & Exploit:** Dengan PRNG yang sudah terduplikasi, skrip memprediksi `ticket id` selanjutnya untuk menghitung angka kemenangan pada *roulette*. Skrip akan bertaruh "All-In" (seluruh balance) pada angka yang pasti menang hingga mencapai target `FLAG_PRICE` (50,000 credits).
