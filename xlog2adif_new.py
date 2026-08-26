#!/usr/bin/env python3
# SY2CYZ  xlog2adi converter περιλαμβάνει και τα ψηφιακά modes
import os
import tkinter as tk
from tkinter import filedialog, messagebox
from tkinter import ttk

def parse_xlog_date(date_str):
    date_str = date_str.strip()
    parts = date_str.split('-')
    if len(parts) == 3:
        day, month, year = parts[0], parts[1], parts[2]
        if len(year) == 2:
            year = "20" + year  # Αν είναι 26 -> 2026
        return f"{year}{month}{day}"
    return date_str.replace("-", "").strip()

def parse_xlog_time(time_str):
    clean_time = time_str.replace(":", "").strip()
    return clean_time[:4] # HHMM

def get_band_from_freq(freq_str):
    try:
        freq = float(freq_str.strip())
        if 1.8 <= freq <= 2.0: return "160m"
        elif 3.5 <= freq <= 3.8: return "80m"
        elif 7.0 <= freq <= 7.2: return "40m"
        elif 10.1 <= freq <= 10.15: return "30m"
        elif 14.0 <= freq <= 14.35: return "20m"
        elif 18.068 <= freq <= 18.168: return "17m"
        elif 21.0 <= freq <= 21.45: return "15m"
        elif 24.89 <= freq <= 24.99: return "12m"
        elif 28.0 <= freq <= 29.7: return "10m"
        elif 50.0 <= freq <= 54.0: return "6m"
        elif 144.0 <= freq <= 148.0: return "2m"
        elif 430.0 <= freq <= 440.0: return "70cm"
        elif 420.0 <= freq <= 450.0: return "70cm"
    except ValueError:
        pass
    return ""

def clean_mode_and_submode(mode_str):
    """
    Κανονικοποιεί το mode σύμφωνα με τα επίσημα πρότυπα ADIF.
    Επιστρέφει μια διπλέτα: (κύριο_mode, submode)
    """
    m = mode_str.strip().upper()

    # Ψηφιακά Modes (Digital Modes)
    if m in ["FT8", "FT-8"]: return "FT8", ""
    if m in ["FT4", "FT-4"]: return "FT4", ""
    if m in ["RTTY", "RY", "RTT"]: return "RTTY", ""
    if m in ["PSK", "PSK31", "BPSK31"]: return "PSK", "BPSK31"
    if m in ["Q65"]: return "Q65", ""
    if m in ["MSK144"]: return "MSK144", ""
    if m in ["JT65", "JT-65"]: return "JT65", ""
    if m in ["JT9", "JT-9"]: return "JT9", ""
    if m in ["JS8", "JS8CALL"]: return "JS8", ""
    if m in ["VARA"]: return "VARA", ""
    if m in ["ARDOP"]: return "ARDOP", ""

    # Παραδοσιακά Modes
    if m in ["CW", "A1A"]: return "CW", ""
    if m in ["USB", "LSB", "SSB", "AM", "FM"]: return "SSB", ""

    # Επιστροφή όπως είναι αν δεν βρεθεί στη λίστα
    return m, ""

def convert_fixed_width_xlog(xlog_path, my_callsign="SY2CYZ"):
    adif_records = []

    with open(xlog_path, 'r', encoding='utf-8', errors='ignore') as f:
        for line in f:
            if not line.strip() or line.startswith('#') or line.startswith('DATE'):
                continue

            qso_date = parse_xlog_date(line[0:15])
            time_on  = parse_xlog_time(line[15:23])
            callsign = line[23:38].strip().upper()
            freq     = line[38:53].strip()
            raw_mode = line[53:68].strip()
            rst_sent = line[68:83].strip()
            rst_rcvd = line[83:98].strip()
            comment  = line[142:].strip()

            if not callsign or callsign.startswith('-'):
                continue

            if freq and '.' not in freq and not freq.startswith('-'):
                try:
                    f_val = float(freq)
                    if f_val > 1000:
                        freq = f"{f_val / 1000.0:.3f}".rstrip('0').rstrip('.')
                except ValueError:
                    pass

            # Εφαρμογή της αυτόματης αναγνώρισης ψηφιακών & αναλογικών modes
            mode, submode = clean_mode_and_submode(raw_mode)

            adif_line = f"<QSO_DATE:{len(qso_date)}>{qso_date}"
            adif_line += f"<TIME_ON:{len(time_on)}>{time_on}"
            adif_line += f"<CALL:{len(callsign)}>{callsign}"
            adif_line += f"<MODE:{len(mode)}>{mode}"

            # Προσθήκη SUBMODE αν υπάρχει (π.χ. BPSK31)
            if submode:
                adif_line += f"<SUBMODE:{len(submode)}>{submode}"

            if rst_sent and not rst_sent.startswith('-'):
                adif_line += f"<RST_SENT:{len(rst_sent)}>{rst_sent}"
            if rst_rcvd and not rst_rcvd.startswith('-'):
                adif_line += f"<RST_RCVD:{len(rst_rcvd)}>{rst_rcvd}"

            if freq and not freq.startswith('-'):
                adif_line += f"<FREQ:{len(freq)}>{freq}"
                band = get_band_from_freq(freq)
                if band:
                    adif_line += f"<BAND:{len(band)}>{band}"

            if comment and not comment.startswith('-'):
                adif_line += f"<COMMENT:{len(comment)}>{comment}"

            adif_line += f"<STATION_CALLSIGN:{len(my_callsign)}>{my_callsign} <EOR>"
            adif_records.append(adif_line)

    header = "ADIF Export from Direct XLOG File\n<ADIF_VER:5>3.1.1\n<PROGRAMID:13>XLOG2ADIF_PY\n<EOH>\n"
    return header + "\n".join(adif_records)

def start_conversion(root, callsign_entry):
    user_callsign = callsign_entry.get().strip().upper()

    if not user_callsign:
        user_callsign = "SY2CYZ"

    file_path = filedialog.askopenfilename(
        title="Επιλέξτε το γνήσιο αρχείο .xlog",
        filetypes=[("Xlog files", "*.xlog"), ("All files", "*.*")]
    )

    if not file_path:
        return

    try:
        adif_content = convert_fixed_width_xlog(file_path, user_callsign)

        output_path = os.path.splitext(file_path)[0] + "_perfect.adi"
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(adif_content)

        qso_count = len(adif_content.splitlines()) - 4
        messagebox.showinfo("Επιτυχία!", f"Η μετατροπή πέτυχε για το διακριτικό {user_callsign}!\nΔημιουργήθηκαν {qso_count} QSOs.\nΑρχείο: {output_path}")
        root.destroy()

    except Exception as e:
        messagebox.showerror("Σφάλμα", f"Παρουσιάστηκε πρόβλημα:\n{str(e)}")

def main():
    root = tk.Tk()
    root.title("XLOG to ADIF Converter")
    root.geometry("380x150")
    root.resizable(False, False)

    root.eval('tk::PlaceWindow . center')

    frame = ttk.Frame(root, padding="20")
    frame.pack(fill=tk.BOTH, expand=True)

    label = ttk.Label(frame, text="Εισάγετε το Διακριτικό σας (Station Callsign):", font=("Arial", 10))
    label.pack(anchor=tk.W, pady=(0, 5))

    callsign_entry = ttk.Entry(frame, font=("Arial", 11, "bold"))
    callsign_entry.insert(0, "SY2CYZ")
    callsign_entry.pack(fill=tk.X, pady=(0, 15))
    callsign_entry.focus()

    submit_button = ttk.Button(frame, text="Επιλογή Αρχείου & Μετατροπή", command=lambda: start_conversion(root, callsign_entry))
    submit_button.pack(fill=tk.X)

    root.bind('<Return>', lambda event: start_conversion(root, callsign_entry))

    root.mainloop()

if __name__ == "__main__":
    main()
