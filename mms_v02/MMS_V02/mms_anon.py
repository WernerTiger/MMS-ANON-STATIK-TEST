"""Independent local PDF candidate generator. Never grants external release."""
import argparse, hashlib, json, re, tempfile, os
from pathlib import Path
import fitz

LABEL = re.compile(r'^\s*(Aufsteller|Bauvorhaben|Projekt(?:nummer|[- ]Nr\.?)?|Architekt(?:in)?|Ingenieur(?:in)?|Auftraggeber|Bauherr(?:in)?)\s*:\s*(.+)$', re.I)

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def candidate(source, output, terms=()):
    source, output = Path(source), Path(output)
    if source.resolve()==output.resolve() or output.exists(): raise ValueError('Neue Ausgabedatei erforderlich')
    terms = tuple(t.strip() for t in terms if t.strip())
    if any(len(t)<3 for t in terms): raise ValueError('Suchbegriffe mindestens drei Zeichen')
    before=sha(source); counts=0; review=[]; expected=[]; drawings=[]
    with tempfile.TemporaryDirectory(dir=output.parent) as tmp:
        work=Path(tmp)/'candidate.pdf'
        with fitz.open(source) as doc:
            if not doc.is_pdf or doc.needs_pass or doc.is_repaired: raise ValueError('PDF nicht unterstützt')
            if doc.get_sigflags()>0: raise ValueError('Signierte PDF nicht unterstützt')
            discovered=set(terms)
            for page in doc:
                for line in page.get_text().splitlines():
                    m=LABEL.match(line)
                    if m: discovered.add(m.group(2).strip())
            for page in doc:
                rects=[]
                for term in sorted(discovered): rects.extend(page.search_for(term))
                if page.get_image_info(): review.append({'page':page.number+1,'reason':'IMAGE_OR_SCAN_REVIEW'})
                if not page.get_text().strip(): review.append({'page':page.number+1,'reason':'NO_TEXT'})
                if page.get_drawings(): review.append({'page':page.number+1,'reason':'VECTOR_VISUAL_REVIEW'})
                # Preserve all words outside selected rectangles; reject collateral text loss.
                expected.append([w[4] for w in page.get_text('words') if not any(fitz.Rect(w[:4]).intersects(r) for r in rects)])
                drawings.append(len(page.get_drawings()))
                for r in rects: page.add_redact_annot(r,fill=(0,0,0))
                if rects: page.apply_redactions(images=2,graphics=0,text=0)
                counts+=len(rects)
                for a in list(page.annots() or []): page.delete_annot(a)
                for w in list(page.widgets() or []): page.delete_widget(w)
                for link in page.get_links(): page.delete_link(link)
            doc.set_toc([])
            doc.scrub(attached_files=True,embedded_files=True,clean_pages=True,hidden_text=True,javascript=True,metadata=True,redactions=False,remove_links=True,reset_fields=True,reset_responses=True,thumbnails=True,xml_metadata=True)
            doc.save(work,garbage=4,clean=True,deflate=True)
        with fitz.open(work) as doc:
            if len(doc)!=len(expected): raise ValueError('Seitenverlust')
            for i,page in enumerate(doc):
                actual=[w[4] for w in page.get_text('words')]
                if actual!=expected[i]: review.append({'page':i+1,'reason':'TEXT_DIFF'})
                if len(page.get_drawings())<drawings[i]: review.append({'page':i+1,'reason':'VECTOR_COUNT_LOSS'})
            blob='\n'.join(p.get_text() for p in doc)+'\n'+str(doc.metadata)
            for x in range(1,doc.xref_length()):
                blob+='\n'+doc.xref_object(x)
            if any(t.casefold() in blob.casefold() for t in discovered): review.append({'reason':'KNOWN_TERM_RESIDUAL'})
        if sha(source)!=before: raise RuntimeError('Original verändert')
        # Never publish as approved; output is local quarantine only.
        os.link(work,output)
    return {'status':'REVIEW_REQUIRED','external_release':False,'redactions':counts,'source_sha256':before,'candidate_sha256':sha(output),'findings':review,'manual_all_pages_required':True}

def main():
    p=argparse.ArgumentParser(); p.add_argument('source'); p.add_argument('output'); p.add_argument('--terms-file'); a=p.parse_args()
    terms=json.loads(Path(a.terms_file).read_text(encoding='utf-8')) if a.terms_file else []
    if not isinstance(terms,list) or not all(isinstance(t,str) for t in terms): raise ValueError('JSON-Liste erwartet')
    print(json.dumps(candidate(a.source,a.output,terms),ensure_ascii=False,indent=2))
if __name__=='__main__': main()
