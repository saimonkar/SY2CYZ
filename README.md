Το αρχείο αυτό έιναι ένα Python script  που μετατρεπει τα αρχεία xlog σε αρχεια adif. 
Κατεβάστε το ,  κάντε το εκτελέσιμο και χησιμοποιήστε το. Θα σας ζητήσει το διακριτικό κλήσης σας και το φάκελο που θα μετατρέψει. 
Αν ΔΕΝ δωσετε διακριτικό θα χρησιμοποιήσει το δικό μου.
Αφού τα δωσετε απλά πατήστε Enter. Τα αρχεία αποθηκεύονται στο ίδιο directory με το αρχικό αρχείο.

Βελτίωση script. Το xlog_xlsxRST2adi.py αναγνωρίζει και αρχεία xlsx και προσθέτει τα πεδία RST_SEND  και RST_RCVD. Αν δεν υπάρχουν στο αρχείο, τα δημιουργεί και θέτει τις τιμές 59.
Απαιτει Python 3 and openpyxl 
Καλές μετατροπές.
SY2CYZ

This file is a Python script that converts xlog files to adif files. 
Download it, make it executable and use it. It will ask you for your callsign and the folder to convert. 
If you DO NOT provide a callsign, the script will use mine (Not so good) .
After giving YOUR CALLSIGN just press enter. The files are saved in the same directory as the original file.
good conversions.

It has been created and tested on Linux Κubuntu 24.04 LTS Needs python3 and openpyxl .
SY2CYZ
