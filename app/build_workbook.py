from pathlib import Path
import csv, json
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.table import Table, TableStyleInfo
ROOT=Path(__file__).resolve().parents[1]
rows=list(csv.DictReader((ROOT/'outputs'/'cost-worksheet.csv').open(encoding='utf-8')))
summary=json.loads((ROOT/'outputs'/'cost-summary.json').read_text())
wb=Workbook(); ws=wb.active; ws.title='Cost Worksheet'
headers=['Record ID','Component','Environment','Requests','Storage (GB)','Unit Cost (CU / 1,000 requests)','Estimated Cost (CU)']
ws.append(headers)
for i,r in enumerate(rows, start=2):
    ws.append([r['record_id'],r['component'],r['environment'],int(r['requests']),float(r['storage_gb']),float(r['unit_cost']),f'=D{i}/1000*F{i}'])
ws.freeze_panes='A2'; ws.auto_filter.ref=f'A1:G{ws.max_row}'
for c in ws[1]: c.font=Font(bold=True,color='FFFFFF'); c.fill=PatternFill('solid',fgColor='244062'); c.alignment=Alignment(wrap_text=True,vertical='center')
ws.row_dimensions[1].height=34
for col,width in enumerate([13,15,15,14,14,31,23],start=1): ws.column_dimensions[get_column_letter(col)].width=width
for row in ws.iter_rows(min_row=2,min_col=7,max_col=7): row[0].number_format='0.0000'
ws.append(['','','','','','',''])
ws.append(['Assumption: unit_cost is interpreted as CU per 1,000 requests solely for this synthetic demonstration. Storage is reported, not priced.'])
ws.merge_cells(start_row=ws.max_row,start_column=1,end_row=ws.max_row,end_column=7)
ws.cell(ws.max_row,1).alignment=Alignment(wrap_text=True)

s=wb.create_sheet('Summary')
s.append(['Metric','Value'])
for k,v in [('Records',summary['record_count']),('Total requests',summary['total_requests']),('Total storage (GB)',summary['total_storage_gb']),('Total estimated cost (CU)',summary['total_estimated_cost_cu'])]: s.append([k,v])
s.append([]); s.append(['By environment','Records','Requests','Storage (GB)','Estimated cost (CU)'])
for env,v in summary['by_environment'].items(): s.append([env,v['records'],v['requests'],v['storage_gb'],v['cost_cu']])
s.append([]); s.append(['By component','Records','Requests','Storage (GB)','Estimated cost (CU)'])
for comp,v in summary['by_component'].items(): s.append([comp,v['records'],v['requests'],v['storage_gb'],v['cost_cu']])
s.append([]); s.append(['Model note','CU is a simulated cost unit; not actual currency/provider pricing.'])
s.column_dimensions['A'].width=34
for col in 'BCDE': s.column_dimensions[col].width=22

b=wb.create_sheet('Budget Monitor')
b.append(['Environment','Actual Estimated Cost (CU)','Synthetic Budget Cap (CU)','Utilization (%)','Status','Warning Threshold (%)'])
for x in summary['budget']['environments']:
    b.append([x['environment'],x['actual_estimated_cost_cu'],x['synthetic_budget_cap_cu'],x['utilization_pct'],x['status'],x['warning_threshold_pct']])
b.append([]); b.append(['Budget note','Illustrative scenario caps only; no billing period was specified in the source.'])
for col,width in enumerate([18,30,28,18,18,25],start=1): b.column_dimensions[get_column_letter(col)].width=width

for sh in wb.worksheets:
    sh.freeze_panes=sh.freeze_panes or 'A2'
    for row in sh.iter_rows():
        for cell in row:
            if cell.row==1 or (cell.value in ('By environment','By component')):
                cell.font=Font(bold=True,color='FFFFFF'); cell.fill=PatternFill('solid',fgColor='244062')
            cell.alignment=Alignment(vertical='center',wrap_text=True)
wb.calculation.fullCalcOnLoad=True; wb.calculation.forceFullCalc=True; wb.calculation.calcMode='auto'
wb.save(ROOT/'outputs'/'cost-worksheet.xlsx')
print('Created outputs/cost-worksheet.xlsx')
