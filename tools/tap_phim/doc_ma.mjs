// Đọc mã nguồn mọi script trong place trên đĩa (chỉ đọc): node doc_ma.mjs <place.rbxl> -> JSON [{ten, ma}]
import {doc} from '../../bao_test_v32/b5/rbxl_doc.mjs';
const r = [], w = x => { if (typeof x.p.Source === 'string') r.push({ten: x.p.Name, ma: x.p.Source}); x.ch.forEach(w); };
doc(process.argv[2]).roots.forEach(w); console.log(JSON.stringify(r));
