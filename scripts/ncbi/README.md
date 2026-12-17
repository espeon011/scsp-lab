# NCBI Virus の配列データ

`scripts/generate_instances.py` で nucleotide / protein のインスタンスを作るための元データ.

[NCBI Virus](https://www.ncbi.nlm.nih.gov/labs/virus/vssi/#/virus) で配列の種類 (Nucleotide / Protein) を選び,
下記のフィルターをかけて Download All Results からランダムサンプル 1000 件をダウンロードした (アクセス日: 2025-08-25).

- Sequence Length: Min 500
- Nucleotide Completeness: complete
- Ambiguous Characters: Max 0

検索条件を保存した URL:

- Nucleotide: https://www.ncbi.nlm.nih.gov/labs/virus/vssi/#/virus?SeqType_s=Nucleotide&Completeness_s=complete&QualNum_i=0&SLen_i=500%20TO%203000000
- Protein: https://www.ncbi.nlm.nih.gov/labs/virus/vssi/#/virus?SeqType_s=Protein&SLen_i=500%20TO%203000000&Completeness_s=complete&QualNum_i=0
