# run below command to create folder structure for SE15 files
TABLES=(
TWTYT
ZAGE_BW
MBEWH
KOND
EKAB
EKBEH
EKBO
EKBZ
EKBZH
EKETH
EKKN
T001K
)

for TABLE in "${TABLES[@]}"
do
  mkdir -p user_input/SE15_Files/$TABLE
  touch user_input/SE15_Files/$TABLE/Game-$TABLE.txt
  touch user_input/SE15_Files/$TABLE/Makro-$TABLE.txt
  touch user_input/SE15_Files/$TABLE/Builders-$TABLE.txt
done
