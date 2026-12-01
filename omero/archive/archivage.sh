#!/bin/bash

DEST="/omero/Globus"
SOURCE="/omero/ManagedRepository"
MONTH1=$(date -d "1 month ago" +%m)
MONTH2=$(date -d "2 month ago" +%m)
#YEAR=2026
#MONTH1=09
#MONTH2=08

if [[ $MONTH1 -eq 12 ]]; then
        YEAR=$(date -d "1 year ago" +%Y)
else
        YEAR=$(date +%Y)
fi

echo "-------------- Delete all archive in Globus folder --------------"

rm -rf "$DEST/*"

date +%c
echo "--------------- Start achivage for $YEAR $MONTH1 and $MONTH2 ---------------"

cd "$SOURCE"
find -type f -regextype posix-extended -regex ".*/$YEAR-($MONTH2|$MONTH1)/.*/.*/.*" -print0 | sudo tar --null -cvf "$DEST/${YEAR}_$MONTH2-$MONTH1.tar.gz" -T -

tar -tf "$DEST/${YEAR}_$MONTH2-$MONTH1.tar.gz" > "$DEST/index${YEAR}_$MONTH2-$MONTH1.index"

echo "----- End of archivage the tranfert to nearline can be done -----"
date +%c

python3 /home/ubuntu/mail_send.py