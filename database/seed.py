"""Sample job listings so the demo works immediately."""
from database.jobs import add_job

SAMPLE_JOBS = [
    ("Data Analyst", "Insight Labs", "Pune",
     "Analyse business data, build dashboards and present insights to stakeholders.",
     "Python, SQL, Excel, Power BI, Data Analysis, Statistics"),
    ("Machine Learning Engineer", "NeuralWorks", "Bengaluru",
     "Build and deploy machine learning models for text and tabular data.",
     "Python, Machine Learning, Scikit-learn, Pandas, NumPy, Git"),
    ("Backend Developer", "CodeNest", "Nagpur",
     "Design REST APIs and database-backed services for a growing product.",
     "Python, Django, REST API, PostgreSQL, SQL, Git, Docker"),
    ("Frontend Developer", "PixelForge", "Remote",
     "Build responsive user interfaces and work closely with designers.",
     "JavaScript, React, HTML, CSS, Git"),
    ("DevOps Engineer", "CloudBridge", "Hyderabad",
     "Automate builds and deployments and keep services observable.",
     "Docker, Kubernetes, Jenkins, Terraform, Linux, CI/CD, Prometheus, Grafana"),
    ("Software Engineering Intern", "Brightside Tech", "Nagpur",
     "Work with a senior team on real features. Strong fundamentals expected.",
     "Python, Data Structures, Algorithms, SQL, Git, OOP"),
    ("Business Analyst", "Meridian Consulting", "Mumbai",
     "Gather requirements, analyse processes and report KPIs to leadership.",
     "SQL, Excel, Power BI, Tableau, Communication, Problem Solving"),
    ("Data Scientist", "Quantix", "Bengaluru",
     "Develop predictive models and run experiments on large datasets.",
     "Python, Machine Learning, Deep Learning, TensorFlow, Pandas, Statistics, SQL"),
    ("Full Stack Developer", "StackWorks", "Remote",
     "Own features from the database to the browser.",
     "JavaScript, React, Node.js, MongoDB, REST API, Git"),
    ("Cloud Engineer", "SkyGrid", "Pune",
     "Design and run secure cloud infrastructure.",
     "AWS, Terraform, Docker, Linux, Python, Kubernetes"),
]


def load_sample_jobs() -> int:
    """Insert the sample jobs and return how many were added."""
    for job in SAMPLE_JOBS:
        add_job(*job)
    return len(SAMPLE_JOBS)
