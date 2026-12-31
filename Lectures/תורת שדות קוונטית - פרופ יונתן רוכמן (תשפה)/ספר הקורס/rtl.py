import pikepdf

with pikepdf.open("qft_full.pdf") as pdf:
    if "/ViewerPreferences" not in pdf.Root:
         pdf.Root.ViewerPreferences = pikepdf.Dictionary()
    pdf.Root.ViewerPreferences.Direction = pikepdf.Name("/R2L")
    pdf.save("QFT.pdf")
