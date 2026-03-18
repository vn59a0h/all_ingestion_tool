# run below command to create folder structure for SE15 files
TABLES=(
A017
A018
EINE
KONBBYH
KONBBYPRQ
KONDN
KOTN203
KOTN201
KOTN202
MAST
STPO
WAKH
WAKP
WRF_BRANDS
WRF6
)

for TABLE in "${TABLES[@]}"
do
  mkdir -p user_input/SE15_Files/$TABLE
  touch user_input/SE15_Files/$TABLE/Game-$TABLE.txt
  touch user_input/SE15_Files/$TABLE/Makro-$TABLE.txt
  touch user_input/SE15_Files/$TABLE/Builders-$TABLE.txt
done
