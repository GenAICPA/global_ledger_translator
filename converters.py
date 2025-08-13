import csv
import xml.etree.ElementTree as ET
import sys

def convert_saft_to_xbrl_gl(saft_file, xbrl_gl_file):
    """
    Converts a SAF-T XML file to an XBRL GL XML file.
    """
    try:
        saft_tree = ET.parse(saft_file)
        saft_root = saft_tree.getroot()

        xbrl_gl_tree = ET.parse('xbrl_gl_template.xml')
        xbrl_gl_root = xbrl_gl_tree.getroot()

        ns_map = {
            'gl-cor': "http://www.xbrl.org/int/gl/cor/2015-03-25",
            'gl-bus': "http://www.xbrl.org/int/gl/bus/2015-03-25",
            'gl-muc': "http://www.xbrl.org/int/gl/muc/2015-03-25",
            'xbrli': "http://www.xbrl.org/2003/instance",
        }
        for prefix, uri in ns_map.items():
            ET.register_namespace(prefix, uri)

        saft_ns = {'n1': 'urn:OECD:StandardAuditFile-Taxation/2.00'}
        header = saft_root.find('n1:Header', saft_ns)

        context_id = "c1"
        context = ET.SubElement(xbrl_gl_root, 'xbrli:context', id=context_id)
        entity = ET.SubElement(context, 'xbrli:entity')
        identifier = ET.SubElement(entity, 'xbrli:identifier', scheme="http://www.test.com")
        period = ET.SubElement(context, 'xbrli:period')

        if header is not None:
            company = header.find('n1:Company', saft_ns)
            if company is not None:
                reg_number = company.find('n1:RegistrationNumber', saft_ns)
                if reg_number is not None:
                    identifier.text = reg_number.text

            selection_criteria = header.find('n1:SelectionCriteria', saft_ns)
            if selection_criteria is not None:
                start_date = selection_criteria.find('n1:SelectionStartDate', saft_ns)
                end_date = selection_criteria.find('n1:SelectionEndDate', saft_ns)
                if start_date is not None and end_date is not None:
                    ET.SubElement(period, 'xbrli:startDate').text = start_date.text
                    ET.SubElement(period, 'xbrli:endDate').text = end_date.text

        master_files = saft_root.find('n1:MasterFiles', saft_ns)
        if master_files is not None:
            customers = master_files.find('n1:Customers', saft_ns)
            if customers is not None:
                for customer in customers.findall('n1:Customer', saft_ns):
                    customer_id = customer.find('n1:CustomerID', saft_ns)
                    customer_name = customer.find('n1:Name', saft_ns)

                    if customer_id is not None and customer_name is not None:
                        identifier = ET.SubElement(xbrl_gl_root, 'gl-cor:identifier', contextRef=context_id)
                        ET.SubElement(identifier, 'gl-cor:identifierType').text = "C"
                        ET.SubElement(identifier, 'gl-cor:identifierCode').text = customer_id.text
                        ET.SubElement(identifier, 'gl-cor:identifierDescription').text = customer_name.text

        source_docs = saft_root.find('n1:SourceDocuments', saft_ns)
        if source_docs is not None:
            sales_invoices = source_docs.find('n1:SalesInvoices', saft_ns)
            if sales_invoices is not None:
                for invoice in sales_invoices.findall('n1:Invoice', saft_ns):
                    invoice_no = invoice.find('n1:InvoiceNo', saft_ns)
                    invoice_date = invoice.find('n1:InvoiceDate', saft_ns)

                    if invoice_no is not None and invoice_date is not None:
                        entry_header = ET.SubElement(xbrl_gl_root, 'gl-cor:entryHeader', contextRef=context_id)
                        ET.SubElement(entry_header, 'gl-cor:documentNumber').text = invoice_no.text
                        ET.SubElement(entry_header, 'gl-cor:documentDate').text = invoice_date.text

                        for line in invoice.findall('n1:Line', saft_ns):
                            line_amount_elem = line.find('n1:InvoiceLineAmount/n1:Amount', saft_ns)
                            debit_credit_indicator = line.find('n1:DebitCreditIndicator', saft_ns)

                            if line_amount_elem is not None and debit_credit_indicator is not None:
                                entry_detail = ET.SubElement(xbrl_gl_root, 'gl-cor:entryDetail', contextRef=context_id)
                                amount = ET.SubElement(entry_detail, 'gl-cor:amount')
                                amount.text = line_amount_elem.text
                                ET.SubElement(entry_detail, 'gl-cor:debitCreditCode').text = debit_credit_indicator.text

        xbrl_gl_tree.write(xbrl_gl_file, encoding='utf-8', xml_declaration=True)
        print(f"Successfully converted {saft_file} to {xbrl_gl_file}")

    except FileNotFoundError:
        print(f"Error: Input file not found at {saft_file}")
        sys.exit(1)
    except ET.ParseError:
        print(f"Error: Could not parse the XML file at {saft_file}")
        sys.exit(1)

def convert_iso21377_to_xbrl_gl(iso_file, xbrl_gl_file):
    """
    Converts an ISO 21377 XML file to an XBRL GL XML file.
    """
    try:
        iso_tree = ET.parse(iso_file)
        iso_root = iso_tree.getroot()

        xbrl_gl_tree = ET.parse('xbrl_gl_template.xml')
        xbrl_gl_root = xbrl_gl_tree.getroot()

        ns_map = {
            'gl-cor': "http://www.xbrl.org/int/gl/cor/2015-03-25",
            'xbrli': "http://www.xbrl.org/2003/instance",
        }
        for prefix, uri in ns_map.items():
            ET.register_namespace(prefix, uri)

        iso_ns = {'ns': 'http://schemas.iso.org/AdcsML/Messages/AdcGlTrialBalance-v1'}
        context_id_counter = 1

        for gl_trial_bal in iso_root.findall('ns:GlTrialBal', iso_ns):
            context_id = f"c{context_id_counter}"
            context_id_counter += 1

            context = ET.SubElement(xbrl_gl_root, 'xbrli:context', id=context_id)
            entity = ET.SubElement(context, 'xbrli:entity')
            identifier = ET.SubElement(entity, 'xbrli:identifier', scheme="http://www.iso.org")
            identifier.text = "SampleCompany"
            period = ET.SubElement(context, 'xbrli:period')

            fisc_yr = gl_trial_bal.find('ns:FiscYr', iso_ns)
            if fisc_yr is not None:
                ET.SubElement(period, 'xbrli:instant').text = f"{fisc_yr.text}-01-01"

            entry_header = ET.SubElement(xbrl_gl_root, 'gl-cor:entryHeader', contextRef=context_id)

            gl_acnt_nr = gl_trial_bal.find('ns:GlAcntNr', iso_ns)
            if gl_acnt_nr is not None:
                account = ET.SubElement(entry_header, 'gl-cor:account')
                ET.SubElement(account, 'gl-cor:accountMainID').text = gl_acnt_nr.text

            beg_bal = gl_trial_bal.find('ns:BegBal/ns:FuncBal', iso_ns)
            if beg_bal is not None:
                entry_detail_beg = ET.SubElement(xbrl_gl_root, 'gl-cor:entryDetail', contextRef=context_id)
                ET.SubElement(entry_detail_beg, 'gl-cor:amount').text = beg_bal.text
                ET.SubElement(entry_detail_beg, 'gl-cor:debitCreditCode').text = "D"

            end_bal = gl_trial_bal.find('ns:EndBal/ns:FuncBal', iso_ns)
            if end_bal is not None:
                entry_detail_end = ET.SubElement(xbrl_gl_root, 'gl-cor:entryDetail', contextRef=context_id)
                ET.SubElement(entry_detail_end, 'gl-cor:amount').text = end_bal.text
                ET.SubElement(entry_detail_end, 'gl-cor:debitCreditCode').text = "D"

        xbrl_gl_tree.write(xbrl_gl_file, encoding='utf-8', xml_declaration=True)
        print(f"Successfully converted {iso_file} to {xbrl_gl_file}")

    except FileNotFoundError:
        print(f"Error: Input file not found at {iso_file}")
        sys.exit(1)
    except ET.ParseError:
        print(f"Error: Could not parse the XML file at {iso_file}")
        sys.exit(1)

def convert_aicpa_ads_to_xbrl_gl(csv_file, xbrl_gl_file, table_type):
    """
    Converts an AICPA ADS CSV file to an XBRL GL XML file.
    """
    if table_type == 'GL_Detail':
        convert_gl_detail(csv_file, xbrl_gl_file)
    else:
        print(f"Unsupported table type: {table_type}")
        sys.exit(1)

def convert_gl_detail(csv_file, xbrl_gl_file):
    """
    Converts a GL_Detail CSV file to an XBRL GL XML file.
    """
    try:
        xbrl_gl_tree = ET.parse('xbrl_gl_template.xml')
        xbrl_gl_root = xbrl_gl_tree.getroot()

        ns_map = {
            'gl-cor': "http://www.xbrl.org/int/gl/cor/2015-03-25",
            'gl-bus': "http://www.xbrl.org/int/gl/bus/2015-03-25",
            'gl-muc': "http://www.xbrl.org/int/gl/muc/2015-03-25",
            'xbrli': "http://www.xbrl.org/2003/instance",
        }
        for prefix, uri in ns_map.items():
            ET.register_namespace(prefix, uri)

        with open(csv_file, 'r') as f:
            reader = csv.DictReader(f)
            context_id_counter = 1
            for row in reader:
                context_id = f"c{context_id_counter}"
                context_id_counter += 1

                context = ET.SubElement(xbrl_gl_root, 'xbrli:context', id=context_id)
                entity = ET.SubElement(context, 'xbrli:entity')
                identifier = ET.SubElement(entity, 'xbrli:identifier', scheme="http://www.aicpa.org")
                identifier.text = row['Business_Unit_Code']
                period = ET.SubElement(context, 'xbrli:period')
                ET.SubElement(period, 'xbrli:instant').text = row['Effective_Date']

                entry_header = ET.SubElement(xbrl_gl_root, 'gl-cor:entryHeader', contextRef=context_id)
                ET.SubElement(entry_header, 'gl-cor:entryNumber').text = row['Journal_ID']
                ET.SubElement(entry_header, 'gl-cor:entryComment').text = row['JE_Header_Description']
                ET.SubElement(entry_header, 'gl-cor:enteredDate').text = row['Entry_Date']
                ET.SubElement(entry_header, 'gl-cor:enteredBy').text = row['User_ID']

                entry_detail = ET.SubElement(xbrl_gl_root, 'gl-cor:entryDetail', contextRef=context_id)
                ET.SubElement(entry_detail, 'gl-cor:lineNumber').text = row['Journal_ID_Line_Number']
                ET.SubElement(entry_detail, 'gl-cor:detailComment').text = row['JE_Line_Description']
                ET.SubElement(entry_detail, 'gl-cor:amount').text = row['Amount']
                ET.SubElement(entry_detail, 'gl-cor:debitCreditCode').text = row['Amount_Credit_Debit_Indicator']

                account = ET.SubElement(entry_detail, 'gl-cor:account')
                ET.SubElement(account, 'gl-cor:accountMainID').text = row['GL_Account_Number']
                ET.SubElement(account, 'gl-cor:accountSubID').text = row['GL_Subaccount_Number']

        xbrl_gl_tree.write(xbrl_gl_file, encoding='utf-8', xml_declaration=True)
        print(f"Successfully converted {csv_file} to {xbrl_gl_file}")

    except FileNotFoundError:
        print(f"Error: Input file not found at {csv_file}")
        sys.exit(1)
