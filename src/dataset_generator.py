from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
import os
from datetime import date
from docx import Document
import csv

def generate_txt(document, filename):
    output_dir = "data/raw"
    os.makedirs(output_dir, exist_ok=True)

    filepath = os.path.join(output_dir, filename)

    with open(filepath, "w", encoding="utf-8") as file:
        file.write(document["title"] + "\n\n")
        file.write(document["content"])

    print(f"Generated: {filepath}")



def generate_csv(document, filename):

    output_dir = "data/raw"
    os.makedirs(output_dir, exist_ok=True)

    filepath = os.path.join(output_dir, filename)

    records = [
        ["Document ID", "Department", "Title", "Content"]
    ]

    records.append([
        document["metadata"]["document_id"],
        document["metadata"]["department"],
        document["title"],
        document["content"].strip()
    ])

    with open(filepath, "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerows(records)

    print(f"Generated: {filepath}")


def generate_pdf(document, filename):
    output_dir = "data/raw"
    os.makedirs(output_dir, exist_ok=True)

    filepath = os.path.join(output_dir, filename)

    pdf = canvas.Canvas(filepath, pagesize=letter)

    pdf.setFont("Helvetica-Bold", 16)
    pdf.drawString(50, 750, document["title"])

    pdf.setFont("Helvetica", 10)

    y = 720

    for line in document["content"].splitlines():
        if y < 50:
            pdf.showPage()
            pdf.setFont("Helvetica", 10)
            y = 750

        pdf.drawString(50, y, line.strip()[:100])
        y -= 18

    pdf.save()

    print(f"Generated: {filepath}")


def create_metadata(doc_id, department, doc_type, access_level, version):
    return {
        "document_id": doc_id,
        "department": department,
        "document_type": doc_type,
        "access_level": access_level,
        "version": version,
        "created_date": str(date.today())
    }


def generate_docx(document, filename):
    output_dir = "data/raw"
    os.makedirs(output_dir, exist_ok=True)

    filepath = os.path.join(output_dir, filename)

    doc = Document()

    doc.add_heading(document["title"], level=1)

    for line in document["content"].splitlines():
        line = line.strip()

        if line:
            doc.add_paragraph(line)

    doc.save(filepath)

    print(f"Generated: {filepath}")



def get_production_access_policy():
    return {
        "title": "Production Access Policy",
        "department": "IT",
        "content": """
        PRODUCTION ACCESS POLICY

        1. Purpose
        This policy defines the process for obtaining access
        to the company's production environment.

        2. Eligibility
        Employees must complete security training and obtain
        department manager approval before requesting access.

        3. Request Process
        Step 1: Employee submits an access request through
        the internal access portal.

        Step 2: Department Manager reviews and approves
        the request.

        Step 3: IT Administrator grants production access
        after approval.

        4. Security Restrictions
        Employees must not share production credentials.
        Unauthorized access is strictly prohibited.
        """
    }





def build_document(doc_id, doc_type, access_level, version):
    content = get_production_access_policy()

    metadata = create_metadata(
        doc_id=doc_id,
        department=content["department"],
        doc_type=doc_type,
        access_level=access_level,
        version=version
    )

    return {
        "metadata": metadata,
        "title": content["title"],
        "content": content["content"]
    }


def get_hr_documents():
    return [
        {
            "title": "Employee Leave Policy",
            "department": "HR",
            "content": """
            EMPLOYEE LEAVE POLICY

            Employees are eligible for 20 paid leave days annually.

            Employees must submit leave requests through the
            HR portal at least three working days in advance.

            The reporting manager must approve the request.

            Emergency leave must be reported to the manager
            as soon as possible.
            """
        },
        {
            "title": "Remote Work Policy",
            "department": "HR",
            "content": """
            REMOTE WORK POLICY

            Employees may request remote work up to two days
            per week, subject to manager approval.

            Employees must remain available during official
            working hours.

            Company devices must be used for work-related tasks.
            """
        },
        {
            "title": "Employee Onboarding Policy",
            "department": "HR",
            "content": """
            EMPLOYEE ONBOARDING POLICY

            New employees must complete onboarding within
            their first five working days.

            HR conducts orientation and collects employee
            documentation.

            IT provides the employee with system credentials.
            """
        },
        {
            "title": "Employee Attendance Policy",
            "department": "HR",
            "content": """
            EMPLOYEE ATTENDANCE POLICY

            Employees must maintain a minimum attendance rate of 90%.

            Late arrivals must be reported to the manager within 24 hours.

            Employees are expected to notify their manager in case of absence.
            """
        },
        {
            "title": "Performance Review Policy",
            "department": "HR",
            "content": """
            PERFORMANCE REVIEW POLICY

            Employees will receive annual performance reviews.

            Reviews are conducted by the employee's direct manager.

            Employees must prepare for reviews by documenting their achievements.
            """
        },
        {
            "title": "Employee Benefits Policy",
            "department": "HR",
            "content": """
            EMPLOYEE BENEFITS POLICY

            Employees are eligible for a comprehensive benefits package.

            The benefits package includes health insurance, retirement plans, and paid time off.

            Employees must enroll in benefits during their first month of employment.
            """
        },
        {
            "title": "Recruitment Policy",
            "department": "HR",
            "content": """
            RECRUITMENT POLICY

            The company follows a structured recruitment process to attract and select qualified candidates.

            All job postings must be approved by the relevant department head.

            The HR department is responsible for coordinating the recruitment process.
            """
        },
        {
            "title": "Workplace Conduct Policy",
            "department": "HR",
            "content": """
            WORKPLACE CONDUCT POLICY

            Employees are expected to maintain a professional and respectful work environment.

            Harassment and discrimination of any kind are strictly prohibited.

            Employees must report any violations of this policy to their manager or the HR department.
            """
        },
        
        {
            "title": "Training and Development Policy",
            "department": "HR",
            "content": """
            TRAINING AND DEVELOPMENT POLICY

            Employees are encouraged to participate in training and development opportunities to enhance their skills and career growth.

            The company provides various training programs, including technical skills development, leadership training, and compliance training.

            Employees must complete required training within the specified timeframes.
            """
        },
            
        {
            "title": "Employee Grievance Policy",
            "department": "HR",
            "content": """
            EMPLOYEE GRIEVANCE POLICY

            Employees have the right to file grievances regarding workplace issues.

            All grievances must be submitted in writing and include relevant details.

            The HR department will investigate all grievances and take appropriate action.
            """
        }
    ]

def get_it_documents():
    return [
        {
            "title": "Production Access Policy",
            "department": "IT",
            "content": """
            PRODUCTION ACCESS POLICY

            Employees must complete security training and
            obtain department manager approval.

            Requests must be submitted through the internal
            access portal.

            The department manager reviews the request.
            IT Administrator grants access after approval.
            """
        },
        {
            "title": "Password Security Policy",
            "department": "IT",
            "content": """
            PASSWORD SECURITY POLICY

            Passwords must contain at least 12 characters.

            Employees must not share their passwords.

            Multi-factor authentication is mandatory for
            accessing company systems.

            Suspected account compromise must be reported
            immediately to the IT security team.
            """
        },
        {
            "title": "Incident Response Policy",
            "department": "IT",
            "content": """
            INCIDENT RESPONSE POLICY

            Security incidents must be reported to the
            IT security team immediately.

            The security team investigates the incident.

            Critical incidents must be escalated to the
            IT Security Manager.

            All incidents must be documented.
            """
        },
        {
            "title": "Data Backup Policy",
            "department": "IT",
            "content": """
            DATA BACKUP POLICY

            All data must be backed up regularly.

            Backups must be stored in a secure location.

            The IT department is responsible for managing backups.
            """
        },
        {
            "title": "Network Security Policy",
            "department": "IT",
            "content": """
            NETWORK SECURITY POLICY

            Access to the company network is restricted to authorized users only.

            All network traffic must be monitored for suspicious activity.

            The IT department is responsible for maintaining network security.
            """
        },
        {
            "title": "Software Installation Policy",
            "department": "IT",
            "content": """
            SOFTWARE INSTALLATION POLICY

            Only approved software can be installed on company devices.

            Employees must not install software without IT approval.

            The IT department is responsible for managing software installations.
            """
        },
            
        {
            "title": "Email Security Policy",
            "department": "IT",
            "content": """
            EMAIL SECURITY POLICY

            Employees must not click on suspicious links or download attachments from unknown senders.

            All email communications must be monitored for security threats.

            The IT department is responsible for managing email security.
            """
        },
            
        {
            "title": "Access Control Policy",
            "department": "IT",
            "content": """
            ACCESS CONTROL POLICY

            Access to company resources is restricted to authorized users only.

            All access attempts must be logged and monitored.

            The IT department is responsible for managing access control.
            """
        },
           
        {
            "title": "Data Retention Policy",
            "department": "IT",
            "content": """
            DATA RETENTION POLICY

            Company data must be retained for the required period.

            Data must be disposed of securely when the retention period expires.

            The IT department is responsible for managing data retention.
            """
        },
            
        {
            "title": "Disaster Recovery Policy",
            "department": "IT",
            "content": """
            DISASTER RECOVERY POLICY

            The company must have a plan in place to recover from potential disasters.

            Regular backups must be performed and tested.

            The IT department is responsible for managing disaster recovery.
            """
        }
            
    ]

def get_finance_documents():
    return [
        {
            "title": "Expense Reimbursement Policy",
            "department": "Finance",
            "content": """
            EXPENSE REIMBURSEMENT POLICY

            Employees can claim reimbursement for approved
            business-related expenses.

            Claims must be submitted within 30 days of
            the expense date.

            The reporting manager must approve the claim.

            Finance verifies the claim and processes
            eligible reimbursements.
            """
        },
        {
            "title": "Invoice Processing Policy",
            "department": "Finance",
            "content": """
            INVOICE PROCESSING POLICY

            All vendor invoices must be submitted to
            the Finance department.

            Finance verifies invoice details against
            purchase orders.

            The Finance Manager approves invoices
            exceeding the designated approval threshold.

            Approved invoices are scheduled for payment.
            """
        },
        {
            "title": "Budget Approval Policy",
            "department": "Finance",
            "content": """
            BUDGET APPROVAL POLICY

            Departments must submit annual budget proposals
            to the Finance department.

            Finance reviews proposed budgets.

            The Finance Director approves final budgets.

            Additional budget requests require separate
            approval.
            """
        },
        {
            "title": "Travel Expense Policy",
            "department": "Finance",
            "content": """
            TRAVEL EXPENSE POLICY

            Employees can claim reimbursement for approved
            business-related travel expenses.

            Claims must be submitted within 30 days of
            the expense date.

            The reporting manager must approve the claim.

            Finance verifies the claim and processes
            eligible reimbursements.
            """
        },
        {
            "title": "Procurement Policy",
            "department": "Finance",
            "content": """
            PROCUREMENT POLICY

            All purchases must be made through the approved
            vendor list.

            Purchase orders must be submitted to the Procurement
            department.

            The Procurement Manager approves purchase orders
            exceeding the designated approval threshold.

            Approved purchase orders are processed for delivery.
            """
        },
            
        {
            "title": "Financial Audit Policy",
            "department": "Finance",
            "content": """
            FINANCIAL AUDIT POLICY

            All financial transactions must be subject to regular audits.

            The Finance department is responsible for conducting audits.

            Findings from audits must be reported to the Finance Director.

            Corrective actions must be taken to address any identified issues.
            """
        },
           
       {
            "title": "Payment Processing Policy",
            "department": "Finance",
            "content": """
            PAYMENT PROCESSING POLICY

            All payment requests must be submitted through the approved system.

            The Finance department is responsible for processing payments.

            Payments are made on a weekly basis.

            Any discrepancies must be reported to the Finance department.
            """
        },

        {
            "title": "Vendor Management Policy",
            "department": "Finance",
            "content": """
            VENDOR MANAGEMENT POLICY

            All vendors must be approved before engaging in business transactions.

            The Procurement department is responsible for managing vendor relationships.

            Vendors must meet specific criteria for approval.

            Regular reviews of vendor performance are conducted.
            """
        },
        {
            "title": "Payroll Processing Policy",
            "department": "Finance",
            "content": """
            PAYROLL PROCESSING POLICY

            All payroll requests must be submitted through the approved system.

            The Finance department is responsible for processing payroll.

            Payroll is distributed on a bi-weekly basis.

            Any discrepancies must be reported to the Finance department.
            """
        },
        {
            "title": "Financial Reporting Policy",
            "department": "Finance",
            "content": """
            FINANCIAL REPORTING POLICY

            All financial reports must be submitted according to the established schedule.

            The Finance department is responsible for compiling and reviewing financial reports.

            Reports are distributed to relevant stakeholders on a monthly basis.

            Any discrepancies must be reported to the Finance department.
            """
            
        }
    ]

def get_all_documents():
    documents = []

    documents.extend(get_hr_documents())
    documents.extend(get_it_documents())
    documents.extend(get_finance_documents())

    return documents


def add_metadata_to_documents(documents):
    processed_documents = []

    department_codes = {
        "HR": "HR",
        "IT": "IT",
        "Finance": "FIN"
    }

    department_counters = {
        "HR": 0,
        "IT": 0,
        "Finance": 0
    }

    for document in documents:
        department = document["department"]

        department_counters[department] += 1

        doc_id = (
            department_codes[department]
            + str(department_counters[department]).zfill(3)
        )

        metadata = create_metadata(
            doc_id=doc_id,
            department=department,
            doc_type="Company Policy",
            access_level="Internal",
            version="1.0"
        )

        processed_documents.append({
            "metadata": metadata,
            "title": document["title"],
            "content": document["content"]
        })

    return processed_documents
    
def generate_all_files(documents):

    for document in documents:

        filename_base = document["metadata"]["document_id"].lower()

        generate_pdf(document, filename_base + ".pdf")
        generate_docx(document, filename_base + ".docx")
        generate_txt(document, filename_base + ".txt")
        generate_csv(document, filename_base + ".csv")


if __name__ == "__main__":
    all_documents = get_all_documents()

    processed_documents = add_metadata_to_documents(all_documents)

    generate_all_files(processed_documents)

    print("Dataset generation completed!")
