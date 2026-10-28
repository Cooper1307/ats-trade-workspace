import re

with open(r'D:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月22日fabian两个电梯pcb板物流填写信息\单票下单.html', 'r', encoding='utf-8') as f:
    html = f.read()

# Let's find all text blocks between major section titles
sections = [
    '基本信息',
    '收件人信息',
    '海关申报品信息',
    '保险信息',
    '平台信息',
    '发货要求',
    '包裹限制',
    '承诺函'
]

print("Length of HTML:", len(html))

# Let's search for all form controls and their values or states
# Let's write a regex that matches every label and its following inputs/selects/textareas
form_items = re.findall(r'<div class="ant-row ant-form-item[^"]*">(.*?)</div>\s*</div>\s*</div>', html, re.DOTALL)
print("Form items count:", len(form_items))

with open('full_form_inspection.txt', 'w', encoding='utf-8') as out:
    for i, item in enumerate(form_items):
        # find label
        m_lbl = re.search(r'<label[^>]*>(.*?)</label>', item, re.DOTALL)
        lbl = re.sub(r'<[^>]+>', '', m_lbl.group(1)).strip() if m_lbl else 'NO_LABEL'
        lbl = lbl.replace('&nbsp;', ' ')
        
        # find all text
        text_nodes = re.findall(r'>([^<]+)<', item)
        text_nodes = [t.strip() for t in text_nodes if t.strip() and not t.strip().startswith('&nbsp;')]
        
        # find inputs
        inputs = re.findall(r'<input[^>]*>', item)
        input_details = []
        for inp in inputs:
            v = re.search(r'value="([^"]*)"', inp)
            val = v.group(1) if v else None
            p = re.search(r'placeholder="([^"]*)"', inp)
            pl = p.group(1) if p else None
            t = re.search(r'type="([^"]*)"', inp)
            tp = t.group(1) if t else None
            checked = 'checked' in inp
            input_details.append({'type': tp, 'val': val, 'placeholder': pl, 'checked': checked, 'raw': inp})
            
        out.write(f'[{i+1}] Label: {lbl}\n')
        out.write(f'     Text nodes: {text_nodes}\n')
        out.write(f'     Inputs: {input_details}\n\n')

print("Wrote full_form_inspection.txt")
