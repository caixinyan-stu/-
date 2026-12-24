"""Self-contained readable review page; embeds the exported scientific figures."""
from pathlib import Path
import base64
import html
import re

root=Path(__file__).resolve().parents[1]

def inline(text):
    text=html.escape(text)
    text=re.sub(r'\*\*(.+?)\*\*',r'<strong>\1</strong>',text)
    text=re.sub(r'`([^`]+)`',r'<code>\1</code>',text)
    text=re.sub(r'(https?://[^\s，。；）&]+)',r'<a href="\1">\1</a>',text)
    return text

def render(md):
    lines=md.splitlines();parts=[];i=0
    while i<len(lines):
        line=lines[i].strip()
        if not line:i+=1;continue
        image=re.fullmatch(r'!\[(.*?)\]\((.*?)\)',line)
        if image:
            data=base64.b64encode((root/image[2]).read_bytes()).decode()
            parts.append(f'<figure><img alt="{html.escape(image[1])}" src="data:image/png;base64,{data}"><figcaption>{inline(image[1])}</figcaption></figure>')
        elif line.startswith('|'):
            table=[]
            while i<len(lines) and lines[i].startswith('|'):
                cells=[c.strip() for c in lines[i].strip('|').split('|')]
                if not all(re.fullmatch(r'[-:]+',c) for c in cells):table.append(cells)
                i+=1
            parts.append('<div class="table-wrap"><table>')
            for j,cells in enumerate(table):
                tag='th' if j==0 else 'td'
                parts.append('<tr>'+''.join(f'<{tag}>{inline(c)}</{tag}>' for c in cells)+'</tr>')
            parts.append('</table></div>');continue
        elif line.startswith('# '):parts.append(f'<h1>{inline(line[2:])}</h1>')
        elif line.startswith('## '):parts.append(f'<h2>{inline(line[3:])}</h2>')
        elif line.startswith('- '):
            parts.append('<ul>')
            while i<len(lines) and lines[i].startswith('- '):
                parts.append(f'<li>{inline(lines[i][2:])}</li>');i+=1
            parts.append('</ul>');continue
        else:parts.append(f'<p>{inline(line)}</p>')
        i+=1
    return '\n'.join(parts)

main=(root/'组织蛋白组_阶段报告.md').read_text(encoding='utf-8')
main=main.replace('本阶段尚未完成通路富集、独立正常组织确认、类器官定量、最终课程论文/PPT。','探索性通路结果见本页附录。本阶段尚未完成独立正常组织确认、类器官定量、最终课程论文/PPT。')
main+='\n\n'+(root/'Reactome_探索性通路分析.md').read_text(encoding='utf-8')
body=render(main)
page='''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>胰腺癌组织蛋白组阶段报告</title><style>
body{font:16px/1.8 system-ui,"Microsoft YaHei",sans-serif;max-width:1050px;margin:40px auto;padding:0 24px;color:#233142;background:#fff}h1{font-size:30px;color:#173c54;line-height:1.4;margin:48px 0 20px}h2{font-size:22px;margin:36px 0 16px;color:#173c54}p,li{overflow-wrap:anywhere}a{color:#166d9a}table{width:100%;border-collapse:collapse;font-size:14px;margin:20px 0}th{background:#edf3f7;text-align:left}td,th{padding:10px;border-bottom:1px solid #dbe3e9}tr:nth-child(even){background:#fafcfd}.table-wrap{overflow-x:auto}figure{margin:32px 0}img{max-width:100%;height:auto}figcaption{font-size:14px;color:#566876;text-align:center}code{font-family:Consolas,monospace;background:#f1f4f6;padding:2px 5px}@media print{body{font-size:11pt;margin:0}h2{break-after:avoid}figure{break-inside:avoid}a{color:inherit;text-decoration:none}}
</style></head><body>'''+body+'</body></html>'
(root/'组织蛋白组_阶段报告.html').write_text(page,encoding='utf-8')
print('HTML rebuilt with',page.count('<figure>'),'embedded figures and',page.count('<table>'),'tables')
