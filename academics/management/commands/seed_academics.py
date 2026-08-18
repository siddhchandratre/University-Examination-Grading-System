"""
Seeds the database with realistic sample data for the University Examination
& Grading System (V1 — Academic Structure): 8 departments, 64 semesters,
~420 subjects and ~185 professors.

    python manage.py seed_academics            # add to existing data
    python manage.py seed_academics --flush     # wipe academic tables first
"""
from django.core.management.base import BaseCommand
from django.db import transaction

from academics.models import Department, Semester, Professor, Subject

DEPT_SEED = [
    ("CSE", "Computer Science & Engineering", [
        "Engineering Mathematics I", "Engineering Physics", "Programming Fundamentals", "Basic Electrical Engineering",
        "Engineering Mathematics II", "Digital Logic Design", "Data Structures", "Object Oriented Programming",
        "Discrete Mathematics", "Computer Organization", "Database Management Systems", "Operating Systems",
        "Design & Analysis of Algorithms", "Computer Networks", "Theory of Computation", "Software Engineering",
        "Web Technologies", "Artificial Intelligence", "Machine Learning", "Compiler Design",
        "Cloud Computing", "Information Security", "Distributed Systems", "Big Data Analytics",
        "Human Computer Interaction", "Mobile Application Development", "Cyber Security Fundamentals", "Capstone Project",
    ]),
    ("ECE", "Electronics & Communication Engineering", [
        "Engineering Mathematics I", "Engineering Physics", "Basic Electronics", "Basic Electrical Engineering",
        "Engineering Mathematics II", "Network Theory", "Electronic Devices & Circuits", "Digital Electronics",
        "Signals & Systems", "Analog Communication", "Electromagnetic Field Theory", "Microprocessors & Microcontrollers",
        "Digital Signal Processing", "Control Systems", "Digital Communication", "VLSI Design",
        "Antenna & Wave Propagation", "Embedded Systems", "Optical Communication", "Satellite Communication",
        "Wireless Networks", "RF Circuit Design", "IoT Systems", "Robotics Fundamentals",
        "Nano Electronics", "Radar Systems", "Speech Processing", "Capstone Project",
    ]),
    ("EEE", "Electrical & Electronics Engineering", [
        "Engineering Mathematics I", "Engineering Physics", "Basic Electrical Engineering", "Engineering Graphics",
        "Engineering Mathematics II", "Circuit Theory", "Electrical Machines I", "Electronic Devices & Circuits",
        "Electromagnetic Theory", "Electrical Machines II", "Power Systems I", "Control Systems",
        "Power Electronics", "Power Systems II", "Microprocessors & Interfacing", "Switchgear & Protection",
        "Renewable Energy Systems", "High Voltage Engineering", "Power System Protection", "Smart Grid Technology",
        "AVR & PID Control Systems", "Electric Drives", "Utilisation of Electrical Energy", "Power Quality",
        "Energy Auditing & Management", "Electrical Estimation & Costing", "PV-BESS Systems", "Capstone Project",
    ]),
    ("MECH", "Mechanical Engineering", [
        "Engineering Mathematics I", "Engineering Physics", "Engineering Mechanics", "Engineering Graphics",
        "Engineering Mathematics II", "Strength of Materials", "Thermodynamics", "Manufacturing Processes",
        "Fluid Mechanics", "Theory of Machines", "Machine Design I", "Heat & Mass Transfer",
        "Machine Design II", "Dynamics of Machinery", "Industrial Engineering", "CAD/CAM",
        "Refrigeration & Air Conditioning", "Automobile Engineering", "Robotics & Automation", "Finite Element Analysis",
        "Mechatronics", "Power Plant Engineering", "Operations Research", "Additive Manufacturing",
        "Vibration Engineering", "Renewable Energy Technologies", "Quality Control & Reliability", "Capstone Project",
    ]),
    ("CIVIL", "Civil Engineering", [
        "Engineering Mathematics I", "Engineering Physics", "Engineering Mechanics", "Engineering Graphics",
        "Engineering Mathematics II", "Building Materials & Construction", "Surveying", "Strength of Materials",
        "Fluid Mechanics", "Structural Analysis I", "Concrete Technology", "Geotechnical Engineering",
        "Structural Analysis II", "Design of RCC Structures", "Transportation Engineering", "Water Resources Engineering",
        "Environmental Engineering", "Design of Steel Structures", "Foundation Engineering", "Estimation & Costing",
        "Earthquake Resistant Design", "Construction Management", "Remote Sensing & GIS", "Bridge Engineering",
        "Urban Planning", "Disaster Management", "Sustainable Construction", "Capstone Project",
    ]),
    ("IT", "Information Technology", [
        "Engineering Mathematics I", "Engineering Physics", "Programming Fundamentals", "Basic Electrical Engineering",
        "Engineering Mathematics II", "Data Structures", "Digital Logic Design", "Object Oriented Programming",
        "Database Management Systems", "Computer Networks", "Operating Systems", "Web Technologies",
        "Software Engineering", "Java Programming", "Design & Analysis of Algorithms", "Information Security",
        "Cloud Computing", "Data Warehousing & Mining", "Enterprise Resource Planning", "Mobile Computing",
        "DevOps Practices", "Full Stack Development", "Blockchain Technology", "IT Project Management",
        "Data Visualization", "Quality Assurance & Testing", "Digital Forensics", "Capstone Project",
    ]),
    ("CHEM", "Chemical Engineering", [
        "Engineering Mathematics I", "Engineering Physics", "Engineering Chemistry", "Engineering Graphics",
        "Engineering Mathematics II", "Chemical Process Calculations", "Fluid Flow Operations", "Organic Chemistry",
        "Heat Transfer Operations", "Mechanical Operations", "Mass Transfer Operations I", "Chemical Reaction Engineering I",
        "Mass Transfer Operations II", "Chemical Reaction Engineering II", "Process Instrumentation & Control", "Chemical Technology",
        "Plant Design & Economics", "Petrochemical Engineering", "Environmental Pollution Control", "Polymer Technology",
        "Process Modelling & Simulation", "Biochemical Engineering", "Safety in Chemical Industries", "Energy Technology",
        "Nanotechnology in Chemical Engg", "Catalysis & Catalytic Processes", "Industrial Waste Management", "Capstone Project",
    ]),
    ("MBA", "Management Studies", [
        "Principles of Management", "Managerial Economics", "Financial Accounting", "Business Communication",
        "Organisational Behaviour", "Business Statistics", "Marketing Management", "Human Resource Management",
        "Financial Management", "Operations Management", "Management Information Systems", "Business Law",
        "Strategic Management", "Consumer Behaviour", "Investment Analysis & Portfolio Mgmt", "Supply Chain Management",
        "International Business", "Entrepreneurship Development", "Digital Marketing", "Corporate Governance",
        "Business Analytics", "Project Management", "Change Management", "Mergers & Acquisitions",
        "Service Marketing", "Retail Management", "Business Ethics & CSR", "Capstone Project",
    ]),
]

FIRST_NAMES = ["Aditi", "Rohan", "Meera", "Vikram", "Sneha", "Arjun", "Priya", "Kunal", "Divya", "Rajesh",
               "Neha", "Sanjay", "Pooja", "Amit", "Kavita", "Manish", "Ritu", "Suresh", "Anjali", "Deepak",
               "Swati", "Nikhil", "Ishita", "Vivek", "Anita", "Rahul", "Shreya", "Ajay", "Nandini", "Karan"]
LAST_NAMES = ["Sharma", "Verma", "Kulkarni", "Patil", "Deshmukh", "Iyer", "Nair", "Reddy", "Gupta", "Joshi",
              "Bhat", "Rao", "Mehta", "Chavan", "Pillai", "Shetty", "Kaur", "Singh", "Menon", "Agarwal"]
DESIGNATIONS = ["Assistant Professor", "Associate Professor", "Professor", "Assistant Professor", "Professor"]
SUFFIXES = ["", " Laboratory", " – Elective", " Workshop", " Seminar", " – Applied"]
ACADEMIC_YEAR = "2025–26"


class Command(BaseCommand):
    help = "Seed realistic sample data for departments, semesters, subjects and professors."

    def add_arguments(self, parser):
        parser.add_argument('--flush', action='store_true', help='Delete existing academic records before seeding.')

    @transaction.atomic
    def handle(self, *args, **options):
        if options['flush']:
            Subject.objects.all().delete()
            Semester.objects.all().delete()
            Professor.objects.all().delete()
            Department.objects.all().delete()
            self.stdout.write(self.style.WARNING('Existing academic records cleared.'))

        departments = []
        for i, (code, name, pool) in enumerate(DEPT_SEED):
            dept, _ = Department.objects.get_or_create(
                code=code, defaults={
                    'name': name,
                    'established_year': 2001 + i,
                    'status': 'Inactive' if i == 6 else 'Active',
                })
            departments.append((dept, pool))

        professors_by_dept = {}
        prof_counter = 0
        prof_total, n = 185, len(departments)
        per_dept, remainder = divmod(prof_total, n)
        for di, (dept, _pool) in enumerate(departments):
            count = per_dept + (1 if di < remainder else 0)
            dept_profs = []
            for k in range(count):
                prof_counter += 1
                fn = FIRST_NAMES[(prof_counter * 3 + di) % len(FIRST_NAMES)]
                ln = LAST_NAMES[(prof_counter * 7 + di) % len(LAST_NAMES)]
                emp_id = f"{dept.code}-EMP-{k + 1:03d}"
                prof, _ = Professor.objects.get_or_create(
                    employee_id=emp_id, defaults={
                        'name': f"Dr. {fn} {ln}",
                        'email': f"{fn}.{ln}{k}@university.edu.in".lower(),
                        'department': dept,
                        'designation': DESIGNATIONS[(prof_counter + k) % len(DESIGNATIONS)],
                        'status': 'Inactive' if prof_counter % 17 == 0 else 'Active',
                    })
                dept_profs.append(prof)
            professors_by_dept[dept.id] = dept_profs

        subject_count = 0
        semester_count = 0
        for di, (dept, pool) in enumerate(departments):
            dept_profs = professors_by_dept[dept.id]
            for sem_num in range(1, 9):
                semester, _ = Semester.objects.get_or_create(
                    department=dept, number=sem_num, academic_year=ACADEMIC_YEAR,
                    defaults={'status': 'Active' if sem_num <= 6 else 'Upcoming'})
                semester_count += 1

                global_slot = di * 8 + sem_num
                num_subjects = 7 if (global_slot % 16) < 9 else 6

                for s in range(num_subjects):
                    pool_idx = (sem_num - 1 + s * 3) % len(pool)
                    suffix_idx = (s // len(pool)) % len(SUFFIXES)
                    raw_name = pool[pool_idx] + (SUFFIXES[suffix_idx] if suffix_idx else "")
                    if "Laboratory" in raw_name or "Workshop" in raw_name:
                        credits = 1
                    else:
                        credits = [3, 4, 3, 4, 2][(pool_idx + s) % 5]
                    code = f"{dept.code}{sem_num}{s + 1:02d}"

                    subject, created = Subject.objects.get_or_create(
                        code=code, defaults={
                            'name': raw_name,
                            'department': dept,
                            'semester': semester,
                            'credits': credits,
                            'status': 'Inactive' if (pool_idx + s) % 19 == 0 else 'Active',
                        })
                    if created:
                        subject_count += 1
                        if dept_profs:
                            assigned_count = 1 + ((pool_idx + s) % 2)
                            picks = {dept_profs[(pool_idx + s + a * 5) % len(dept_profs)] for a in range(assigned_count)}
                            subject.professors.set(picks)

        self.stdout.write(self.style.SUCCESS(
            f"Seed complete: {len(departments)} departments, {semester_count} semesters, "
            f"{subject_count} new subjects, {prof_counter} professors."
        ))
