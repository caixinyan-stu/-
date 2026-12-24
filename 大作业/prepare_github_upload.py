"""Stage the selected assignment outputs in the existing GitHub checkout.

Run from the assignment directory. Source files are copied, never moved.
"""
from pathlib import Path
import shutil
import os

root = Path(__file__).resolve().parent
checkout = root / '.github_upload_staging'
target = checkout / '大作业'
excluded_ext = {'.raw', '.mzml', '.pepxml', '.part'}
excluded_names = {'文献1.pdf', '文献2.pdf', 'nihms-1757663.pdf', 'mmc1.pdf', 'supplementaryFiles.zip',
                  'europepmc_fulltext.xml', 'tissue_paper_source.txt', 'organoid_paper_source.txt',
                  'mmc1_text.txt', 'article_source.html'}
excluded_dirs = {'.github_upload_staging', 'node_modules', 'ppt_build', 'ppt_original_based_build',
                 '论文排版检查', 'PDM30论文排版检查', '__pycache__'}
copied = []
skipped = []
for folder, dirs, files in os.walk(root, followlinks=False):
    dirs[:] = [d for d in dirs if d not in excluded_dirs and not (Path(folder) / d).is_junction()]
    for name in files:
        src = Path(folder) / name
        rel = src.relative_to(root)
        if src.is_symlink():
            continue
        if name.startswith('~$') or name.endswith('.inspect.ndjson'):
            skipped.append(rel)
            continue
        if src.suffix.lower() in excluded_ext or name in excluded_names or src.stat().st_size >= 95 * 1024 * 1024:
            skipped.append(rel)
            continue
        dst = target / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
        copied.append(rel)

# Remove copies from any earlier staging run after the exclusion list changes.
for rel in [Path('pancreatic_proteomics/provenance/tissue_paper_source.txt'),
            Path('pancreatic_proteomics/provenance/organoid_paper_source.txt'),
            Path('pancreatic_proteomics/provenance/organoid_resources/europepmc_fulltext.xml'),
            Path('pancreatic_proteomics/provenance/organoid_resources/mmc1_text.txt'),
            Path('LCMS_蛋白组数据/_diagnostics/article_source.html')]:
    candidate = target / rel
    if candidate.is_file():
        candidate.unlink()

readme = target / '上传说明.md'
readme.write_text('''# 大作业文件上传说明

本目录保留课程作业的论文、PPT、代码、图表、样本信息与处理后分析结果。原始数据来自论文所述公开数据库；可用性、筛选与限制见 `pancreatic_proteomics/胰腺癌类器官PDM30蛋白质组探索性研究_论文.md` 和结果目录中的审计文件。

按上传者要求，本次暂不上传大型原始质谱文件（RAW、mzML、pepXML）、未完成下载的 `.part` 文件、外部软件依赖和排版预览。公开仓库也不放入第三方论文PDF及其全文抓取副本；第三方论文可通过正文参考文献中的DOI访问。此处没有将缺失或损坏的原始文件重建为有效数据。

最新论文：`pancreatic_proteomics/胰腺癌类器官PDM30蛋白质组探索性研究_论文.docx`、同名PDF。最新汇报：根目录的 `大作业汇报ppt_原稿美化及方法详解版.pptx`。
''', encoding='utf-8')
(target / '.gitignore').write_text('''*.raw
*.mzML
*.pepXML
*.part
node_modules/
**/ppt_build/
**/ppt_original_based_build/
**/论文排版检查/
**/PDM30论文排版检查/
~$*
*.inspect.ndjson
''', encoding='utf-8')
(target / '.gitattributes').write_text('''* text=auto eol=lf
*.pdf -text -diff
*.docx -text -diff
*.pptx -text -diff
*.png -text -diff
*.jpg -text -diff
*.jpeg -text -diff
*.zip -text -diff
*.gz -text -diff
*.npz -text -diff
*.xlsx -text -diff
''', encoding='utf-8')
print(f'copied={len(copied)} skipped={len(skipped)} bytes={sum((target / p).stat().st_size for p in copied)}')
print(f'target={target}')
