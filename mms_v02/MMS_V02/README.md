# MMS-ANON-STATIK V02 – isolierter Prototyp
Keine Produktivfreigabe. Keine n8n-Integration (AP08 entfällt).

## AP03 – statische Teilprüfung des Fremdprojekts
Archiv SHA256: 2f247beb118470eaa633d042d8f3ef90e2c1463961b9020002a0eb51f84bf3a1; Commit bf4ae651446faebb63e4d7170641b5578f63f642.
- `anonymizer/formats/pdf_handler.py`: `_page_content` vertraut Text ab 20 Zeichen, auch bei Bildinhalten. `apply` nutzt Redaktionen und vollständiges Speichern, aber keine expliziten Grafikparameter.
- Korrektur früherer Einschätzung: `anonymizer/pipeline.py` `_scrub_metadata` (ab Z.379) entfernt Info und XMP; Aufruf Z.851 vor Verifikation. `_literal_residual` ergänzt die Erkennung um bekannte Originalwerte. `_output_text_blob` (ab Z.525) erfasst nicht alle Bild-/Objektinhalte. Kein Nachweis vollständiger Bereinigung.
- `report.py`: keine Originalwerte in Entitäten vorgesehen, aber Ausgabedateiname im Bericht. `pipeline.py` kann Originaldateinamen und Exceptiontexte in Fehlern ausgeben.
- `Anonymizer.bat`: uv sync bei Start; `Install.bat`: PowerShell ExecutionPolicy Bypass. `scripts/fetch_gliner_model.py`: explizite Hugging Face Downloads. `gliner_recognizer.py`: local_files_only=True vorgesehen. `gui/app.py`: native NiceGUI-Oberfläche, Bindung und Laufzeit nicht getestet.
- uv.lock vorhanden; keine aktuelle CVE-Prüfung durchgeführt. Keine LICENSE im Archivhauptverzeichnis. Keine fremden Programmteile übernommen, keine EXE oder Fremdmodule ausgeführt. Kein vollständiger Schadcodeausschluss; dynamische Netzwerk-/Dateisystemprüfung offen.

## AP04/AP06 – unabhängiger Prototyp
Python 3.12 empfohlen. PyMuPDF-Lizenz (AGPL/kommerziell) vor Verteilung prüfen. Version im requirements dient ausschließlich Reproduktion, nicht Sicherheitsfreigabe.
Installation in isolierter Testumgebung mit künstlichen Daten. Nach Installation Netzwerk sperren.
`python -m pip install -r requirements.txt`
`python mms_anon.py original.pdf kandidat.pdf --terms-file begriffe.json`
Optionale lokale JSON-Datei: `["Musterfirma XYZ", "TEST-999"]`.
Erkennt einzeilige beschriftete Felder mit Doppelpunkt, sucht deren Werte auf allen Seiten, redigiert direkt, bereinigt Metadaten, Anhänge, Kommentare, Links, Formulare und Lesezeichen. Original bleibt unverändert. Bild-/Scan- und Vektorseiten werden zur Sichtprüfung markiert; keine OCR oder Logoerkennung implementiert. Textvergleich außerhalb der Redaktionsrechtecke und einfacher Vektorzählvergleich; keine vollständige grafische Integritätsprüfung. Überlappende technische Angaben innerhalb der Redaktionsbereiche können verloren gehen. Keine vollständige PDF-Forensik; unbekannte Namen, Schreibvarianten, mehrzeilige Angaben, Vektorlogos, unsichtbare/komplexe PDF-Objekte können unerkannt bleiben. Ausgabe immer REVIEW_REQUIRED und external_release=false. Nur lokaler Quarantäneordner, niemals automatisch weitergeben. Kein Freigabemechanismus implementiert.

## AP05 – Tests
`python -m unittest discover -s tests -v` lokal ausgeführt; siehe test-results.txt. Zwei Testfälle, keine umfassende Abnahme. GitHub: Ordner als `mms_v02/` im Fork ablegen (ohne dessen .github), Workflow separat nach `.github/workflows/mms-test.yml` kopieren. Workflow manuell starten, nur künstliche Daten. Installiert ausschließlich Prototyp-Abhängigkeit, führt Tests und pip-audit aus. Workflow nicht auf GitHub ausgeführt; keine Ergebnisse des CVE-Scans vorhanden. Keine fremden Starter ausführen. Actions-Versionstags sind nicht SHA-gepinnt; vor produktiver Nutzung härten.

## AP07 – Integrationsvertrag
`from mms_anon import candidate` ; `candidate(source, output, terms)` liefert JSON-kompatibles dict. MCP-Adapter soll nur freigegebene lokale Pfade erlauben, keine beliebigen Pfade aus Modellinput, keine Originalbegriffe protokollieren und external_release=false zwingend respektieren. Der aktuelle MCP-Quellcode liegt nicht vor; Adapter nicht registriert oder auf Proxmox getestet. Kein Internettransfer. Für echte Integration aktuellen MCP-Quellcode bereitstellen. Vor Produktivfreigabe: Presidio/OCR ergänzen, unabhängige Sicht-/Restdatenprüfung, Testkorpus FRILO/PCAE/mb, Lizenz-/CVE-/Laufzeitprüfung und manuelle Freigabe mit Hashbindung.
