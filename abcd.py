import base64
import time
import datetime
from pyresparser import ResumeParser
from pdfminer3.layout import LAParams
from pdfminer3.pdfpage import PDFPage
from pdfminer3.pdfinterp import PDFResourceManager, PDFPageInterpreter
from pdfminer3.converter import TextConverter
import io
import pymysql
import nltk
import random
from flask import Flask, render_template, request

# Define course data
ai_ml_course = [
    ("Machine Learning Crash Course by Google [Free]", "https://developers.google.com/machine-learning/crash-course"),
    ("Machine Learning A-Z by Udemy", "https://www.udemy.com/course/machinelearning/"),
    ("Machine Learning by Andrew NG", "https://www.coursera.org/learn/machine-learning"),
    ("Data Scientist Master Program of Simplilearn (IBM)", "https://www.simplilearn.com/big-data-and-analytics/senior-data-scientist-masters-program-training"),
    ("Data Science Foundations: Fundamentals by LinkedIn", "https://www.linkedin.com/learning/data-science-foundations-fundamentals-5"),
    ("Data Scientist with Python", "https://www.datacamp.com/tracks/data-scientist-with-python"),
    ("Programming for Data Science with Python", "https://www.udacity.com/course/programming-for-data-science-nanodegree--nd104"),
    ("Programming for Data Science with R", "https://www.udacity.com/course/programming-for-data-science-nanodegree-with-R--nd118"),
    ("Introduction to Data Science", "https://www.udacity.com/course/introduction-to-data-science--cd0017"),
    ("Intro to Machine Learning with TensorFlow", "https://www.udacity.com/course/intro-to-machine-learning-with-tensorflow-nanodegree--nd230")
]
ds_course = [
    ("Machine Learning Crash Course by Google [Free]", "https://developers.google.com/machine-learning/crash-course"),
    ("Machine Learning A-Z by Udemy", "https://www.udemy.com/course/machinelearning/"),
    ("Machine Learning by Andrew NG", "https://www.coursera.org/learn/machine-learning"),
    ("Data Scientist Master Program of Simplilearn (IBM)", "https://www.simplilearn.com/big-data-and-analytics/senior-data-scientist-masters-program-training"),
    ("Data Science Foundations: Fundamentals by LinkedIn", "https://www.linkedin.com/learning/data-science-foundations-fundamentals-5"),
    ("Data Scientist with Python", "https://www.datacamp.com/tracks/data-scientist-with-python"),
    ("Programming for Data Science with Python", "https://www.udacity.com/course/programming-for-data-science-nanodegree--nd104"),
    ("Programming for Data Science with R", "https://www.udacity.com/course/programming-for-data-science-nanodegree-with-R--nd118"),
    ("Introduction to Data Science", "https://www.udacity.com/course/introduction-to-data-science--cd0017"),
    ("Intro to Machine Learning with TensorFlow", "https://www.udacity.com/course/intro-to-machine-learning-with-tensorflow-nanodegree--nd230")
]

web_course = [
    ("Django Crash course [Free]", "https://youtu.be/e1IyzVyrLSU"),
    ("Python and Django Full Stack Web Developer Bootcamp", "https://www.udemy.com/course/python-and-django-full-stack-web-developer-bootcamp"),
    ("React Crash Course [Free]", "https://youtu.be/Dorf8i6lCuk"),
    ("ReactJS Project Development Training", "https://www.dotnettricks.com/training/masters-program/reactjs-certification-training"),
    ("Full Stack Web Developer - MEAN Stack", "https://www.simplilearn.com/full-stack-web-developer-mean-stack-certification-training"),
    ("Node.js and Express.js [Free]", "https://youtu.be/Oe421EPjeBE"),
    ("Flask: Develop Web Applications in Python", "https://www.educative.io/courses/flask-develop-web-applications-in-python"),
    ("Full Stack Web Developer by Udacity", "https://www.udacity.com/course/full-stack-web-developer-nanodegree--nd0044"),
    ("Front End Web Developer by Udacity", "https://www.udacity.com/course/front-end-web-developer-nanodegree--nd0011"),
    ("Become a React Developer by Udacity", "https://www.udacity.com/course/react-nanodegree--nd019")
]

android_course = [
    ("Android Development for Beginners [Free]", "https://youtu.be/fis26HvvDII"),
    ("Android App Development Specialization", "https://www.coursera.org/specializations/android-app-development"),
    ("Associate Android Developer Certification", "https://grow.google/androiddev/#?modal_active=none"),
    ("Become an Android Kotlin Developer by Udacity", "https://www.udacity.com/course/android-kotlin-developer-nanodegree--nd940"),
    ("Android Basics by Google", "https://www.udacity.com/course/android-basics-nanodegree-by-google--nd803"),
    ("The Complete Android Developer Course", "https://www.udemy.com/course/complete-android-n-developer-course/"),
    ("Building an Android App with Architecture Components", "https://www.linkedin.com/learning/building-an-android-app-with-architecture-components"),
    ("Android App Development Masterclass using Kotlin", "https://www.udemy.com/course/android-oreo-kotlin-app-masterclass/"),
    ("Flutter & Dart - The Complete Flutter App Development Course", "https://www.udemy.com/course/flutter-dart-the-complete-flutter-app-development-course/"),
    ("Flutter App Development Course [Free]", "https://youtu.be/rZLR5olMR64")
]

ios_course = [
    ("IOS App Development by LinkedIn", "https://www.linkedin.com/learning/subscription/topics/ios"),
    ("iOS & Swift - The Complete iOS App Development Bootcamp", "https://www.udemy.com/course/ios-13-app-development-bootcamp/"),
    ("Become an iOS Developer", "https://www.udacity.com/course/ios-developer-nanodegree--nd003"),
    ("iOS App Development with Swift Specialization", "https://www.coursera.org/specializations/app-development"),
    ("Mobile App Development with Swift", "https://www.edx.org/professional-certificate/curtinx-mobile-app-development-with-swift"),
    ("Swift Course by LinkedIn", "https://www.linkedin.com/learning/subscription/topics/swift-2"),
    ("Objective-C Crash Course for Swift Developers", "https://www.udemy.com/course/objectivec/"),
    ("Learn Swift by Codecademy", "https://www.codecademy.com/learn/learn-swift"),
    ("Swift Tutorial - Full Course for Beginners [Free]", "https://youtu.be/comQ1-x2a1Q"),
    ("Learn Swift Fast - [Free]", "https://youtu.be/FcsY1YPBwzQ")
]

uiux_course = [
    ("Google UX Design Professional Certificate", "https://www.coursera.org/professional-certificates/google-ux-design"),
    ("UI / UX Design Specialization", "https://www.coursera.org/specializations/ui-ux-design"),
    ("The Complete App Design Course - UX, UI and Design Thinking", "https://www.udemy.com/course/the-complete-app-design-course-ux-and-ui-design/"),
    ("UX & Web Design Master Course: Strategy, Design, Development", "https://www.udemy.com/course/ux-web-design-master-course-strategy-design-development/"),
    ("DESIGN RULES: Principles + Practices for Great UI Design", "https://www.udemy.com/course/design-rules/"),
    ("Become a UX Designer by Udacity", "https://www.udacity.com/course/ux-designer-nanodegree--nd578"),
    ("Adobe XD Tutorial: User Experience Design Course [Free]", "https://youtu.be/68w2VwalD5w"),
    ("Adobe XD for Beginners [Free]", "https://youtu.be/WEljsc2jorI"),
    ("Adobe XD in Simple Way", "https://learnux.io/course/adobe-xd")
]

cloud_course = [
    ("Google Cloud Platform (GCP) Professional Cloud Architect Certification", "https://cloud.google.com/certification/cloud-architect"),
    ("Amazon Web Services (AWS) Certified Solutions Architect - Associate", "https://aws.amazon.com/certification/certified-solutions-architect-associate/"),
    ("Microsoft Certified: Azure Solutions Architect Expert", "https://learn.microsoft.com/en-us/certifications/azure-solutions-architect"),
    ("Cloud Computing Specialization by Coursera", "https://www.coursera.org/specializations/cloud-computing"),
    ("Cloud Computing Fundamentals by edX", "https://www.edx.org/learn/cloud-computing"),
    ("Introduction to Cloud Computing by Udacity", "https://www.udacity.com/course/intro-to-cloud-computing--ud080"),
    ("AWS Cloud Practitioner Essentials (Second Edition) [Free]", "https://www.aws.training/Details/Curriculum?id=60697"),
    ("Google Cloud Platform Fundamentals: Core Infrastructure [Free]", "https://www.coursera.org/learn/gcp-fundamentals"),
    ("Microsoft Azure Fundamentals [Free]", "https://docs.microsoft.com/en-us/learn/certifications/azure-fundamentals"),
]


resume_videos = [
    ("Resume Video 1", "https://youtu.be/y8YH0Qbu5h4", "Resume Video", "resume_videos"),
    ("Resume Video 2", "https://youtu.be/J-4Fv8nq1iA", "Resume Video", "resume_videos"),
    ("Resume Video 3", "https://youtu.be/yp693O87GmM", "Resume Video", "resume_videos"),
    ("Resume Video 4", "https://youtu.be/UeMmCex9uTU", "Resume Video", "resume_videos"),
    ("Resume Video 5", "https://youtu.be/dQ7Q8ZdnuN0", "Resume Video", "resume_videos"),
    ("Resume Video 6", "https://youtu.be/HQqqQx5BCFY", "Resume Video", "resume_videos"),
    ("Resume Video 7", "https://youtu.be/CLUsplI4xMU", "Resume Video", "resume_videos"),
    ("Resume Video 8", "https://youtu.be/pbczsLkv7Cc", "Resume Video", "resume_videos"),
]

interview_videos = [
    ("Interview Video 1", "https://youtu.be/Ji46s5BHdr0", "Interview Video", "interview_videos"),
    ("Interview Video 2", "https://youtu.be/seVxXHi2YMs", "Interview Video", "interview_videos"),
    ("Interview Video 3", "https://youtu.be/9FgfsLa_SmY", "Interview Video", "interview_videos"),
    ("Interview Video 4", "https://youtu.be/2HQmjLu-6RQ", "Interview Video", "interview_videos"),
    ("Interview Video 5", "https://youtu.be/DQd_AlIvHUw", "Interview Video", "interview_videos"),
    ("Interview Video 6", "https://youtu.be/oVVdezJ0e7w", "Interview Video", "interview_videos"),
    ("Interview Video 7", "https://youtu.be/JZK1MZwUyUU", "Interview Video", "interview_videos"),
    ("Interview Video 8", "https://youtu.be/CyXLhHQS3KY", "Interview Video", "interview_videos"),
]

cloud_course = [
    ("AWS Certified Solutions Architect - Associate", "https://aws.amazon.com/certification/certified-solutions-architect-associate/"),
    ("Microsoft Certified: Azure Solutions Architect Expert", "https://learn.microsoft.com/en-us/certifications/azure-solutions-architect"),
    ("Google Cloud Certified - Professional Cloud Architect", "https://cloud.google.com/certification/cloud-architect"),
    ("Cloud Computing Specialization by University of Illinois", "https://www.coursera.org/specializations/cloud-computing"),
    ("Cloud Computing Foundations: Big Data & Machine Learning", "https://www.linkedin.com/learning/cloud-computing-foundations-big-data-machine-learning"),
    ("Cloud Computing with AWS", "https://www.udemy.com/course/aws-certified-cloud-practitioner/"),
    ("Google Cloud Platform Fundamentals: Core Infrastructure", "https://www.coursera.org/learn/gcp-fundamentals"),
    ("Azure Fundamentals", "https://docs.microsoft.com/en-us/learn/certifications/exams/az-900"),
    ("Introduction to Cloud Computing", "https://www.coursera.org/learn/cloud-computing"),
    ("Cloud Computing for Beginners", "https://www.udemy.com/course/cloud-computing-for-beginners/"),
    ("AWS Cloud Practitioner Essentials", "https://www.aws.training/Details/Curriculum?id=60643"),
    ("Cloud Architecture with Google Cloud", "https://www.coursera.org/learn/cloud-architecture-google-cloud"),
    ("Cloud Computing for Data Science", "https://www.udemy.com/course/cloud-computing-for-data-science/"),
    ("Cloud Security by Google Cloud", "https://www.coursera.org/learn/cloud-security"),
    ("IBM Cloud Essentials", "https://www.ibm.com/cloud/learn/essentials"),
    ("Cloud Computing Development Fundamentals", "https://www.edx.org/professional-certificate/ibm-cloud-computing-dev-fundamentals"),
    ("Cloud Computing: IaaS, SaaS, PaaS, and Everything in Between", "https://www.udemy.com/course/cloud-computing-iaas-paas-saas-and-everything-else-you-need-to-know/"),
    ("DevOps on AWS", "https://www.udemy.com/course/devops-on-aws/"),
    ("Cloud Native Architecture with Kubernetes", "https://www.udemy.com/course/cloud-native-architecture-with-kubernetes/"),
    ("Serverless Concepts", "https://www.serverless.com/learn/"),
]
database_course = [
    ("Database Management Essentials by Coursera", "https://www.coursera.org/learn/database-management"),
    ("The Complete SQL Bootcamp by Udemy", "https://www.udemy.com/course/the-complete-sql-bootcamp/"),
    ("Introduction to Databases by Stanford University", "https://online.stanford.edu/courses/soe-ycs0007-introduction-databases"),
    ("SQL for Data Science by Coursera", "https://www.coursera.org/learn/sql-for-data-science"),
    ("SQL - MySQL for Data Analytics and Business Intelligence by Udemy", "https://www.udemy.com/course/sql-mysql-for-data-analytics-and-business-intelligence/"),
    ("MongoDB - The Complete Developer's Guide 2021 by Udemy", "https://www.udemy.com/course/mongodb-the-complete-developers-guide/"),
    ("PostgreSQL: From Beginner to Pro by Udemy", "https://www.udemy.com/course/postgresql-from-beginner-to-pro/"),
    ("Oracle SQL Developer Training by Oracle", "https://www.oracle.com/database/technologies/appdev/sqldeveloper-landing.html"),
    ("Data Engineering, Big Data, and Machine Learning on GCP by Coursera", "https://www.coursera.org/specializations/gcp-data-machine-learning"),
    ("Database Design and Management Specialization by Coursera", "https://www.coursera.org/specializations/database-management")
]
networking_course = [
    ("Cisco CCNA 200-301 Complete Course by Udemy", "https://www.udemy.com/course/cisco-ccna-complete-course-200-301/"),
    ("Computer Networking: Networking Fundamentals & Essentials by Udemy", "https://www.udemy.com/course/networking-fundamentals/"),
    ("The Complete Networking Fundamentals Course by Udemy", "https://www.udemy.com/course/networking-fundamentals/"),
    ("CompTIA Network+ Certification by Coursera", "https://www.coursera.org/professional-certificates/comptia-network"),
    ("Networking in Google Cloud Platform by Coursera", "https://www.coursera.org/learn/networking-google-cloud-platform"),
    ("Introduction to Networking for Complete Beginners by YouTube", "https://youtu.be/wBp0Rb-ZJak"),
    ("Computer Networking Complete Course by LinkedIn Learning", "https://www.linkedin.com/learning/computer-networking-complete-course"),
    ("CCNA 200-301 Training by Cisco", "https://www.cisco.com/c/en/us/training-events/training-certifications/certifications/associate/ccna.html"),
    ("Juniper Networks Certification Programs", "https://www.juniper.net/us/en/training/certification/"),
    ("AWS Certified Advanced Networking by Udemy", "https://www.udemy.com/course/aws-certified-advanced-networking/"),
]

programming_course = [
    ("Python Programming Course by Codecademy", "https://www.codecademy.com/learn/learn-python"),
    ("Java Programming Masterclass for Software Developers", "https://www.udemy.com/course/java-the-complete-java-developer-course/"),
    ("JavaScript: Understanding the Weird Parts", "https://www.udemy.com/course/understand-javascript/"),
    ("C++ Programming Tutorial for Beginners", "https://www.udemy.com/course/free-learn-c-tutorial-beginners/"),
    ("Ruby Programming Language", "https://www.ruby-lang.org/en/documentation/"),
    ("PHP for Beginners", "https://www.udemy.com/course/php-for-complete-beginners-includes-msql-object-oriented/"),
    ("Swift Programming Course for iOS Development", "https://www.udemy.com/course/ios-13-app-development-bootcamp/"),
    ("Learn Kotlin Programming", "https://www.udemy.com/course/kotlin-for-android-beginner-to-advanced/"),
    ("Go Programming Language Fundamentals", "https://www.udemy.com/course/learn-how-to-code/"),
    ("R Programming for Data Science", "https://www.udemy.com/course/r-programming-for-data-science-and-statistics/"),
]


# Download NLTK resources
# nltk.download('punkt')

app = Flask(__name__, template_folder='D:\\clg\\Mini_project1\\personality_prediction\\templates\\')

def pdf_reader(file):
    resource_manager = PDFResourceManager()
    fake_file_handle = io.StringIO()
    converter = TextConverter(resource_manager, fake_file_handle, laparams=LAParams())
    page_interpreter = PDFPageInterpreter(resource_manager, converter)
    with open(file, 'rb') as fh:
        for page in PDFPage.get_pages(fh, caching=True, check_extractable=True):
            page_interpreter.process_page(page)
        text = fake_file_handle.getvalue()

    converter.close()
    fake_file_handle.close()
    return text

import base64

def course_recommender(course_list, extracted_skills):
    field_scores = {
        'ai_ml_keywords' : 0,
        'Data Science': 0,
        'Web Development': 0,
        'Android Development': 0,
        'iOS Development': 0,
        'UI-UX Development': 0,
        'Cloud_keyword': 0,
        'database_keywords' : 0,
        'networking_keywords' :0,
        'programming_keywords' :0
    }

    field_keywords = {
        'ai_ml_keywords' : ['artificial intelligence', 'machine learning', 'deep learning', 'neural networks', 'natural language processing', 'computer vision', 'tensorflow', 'keras', 'pytorch', 'scikit-learn', 'data science', 'data mining', 'big data', 'reinforcement learning', 'unsupervised learning', 'supervised learning'],
        'Data Science': ['tensorflow', 'keras', 'pytorch', 'machine learning', 'deep learning', 'flask', 'streamlit'],
        'Web Development': ['react', 'django', 'node js', 'react js', 'php', 'laravel', 'magento', 'wordpress', 'javascript', 'angular js', 'c#', 'flask'],
        'Android Development': ['android', 'android development', 'flutter', 'kotlin', 'xml', 'kivy'],
        'iOS Development': ['ios', 'ios development', 'swift', 'cocoa', 'cocoa touch', 'xcode'],
        'UI-UX Development': ['ux', 'adobe xd', 'figma', 'zeplin', 'balsamiq', 'ui', 'prototyping', 'wireframes', 'storyframes', 'adobe photoshop', 'photoshop', 'editing', 'adobe illustrator', 'illustrator', 'adobe after effects', 'after effects', 'adobe premier pro', 'premier pro', 'adobe indesign', 'indesign', 'wireframe', 'solid', 'grasp', 'user research', 'user experience'],
        'Cloud_keyword':['aws', 'azure', 'google cloud', 'cloud computing', 'serverless', 'devops', 'kubernetes'],
        'database_keywords' : ['database', 'sql', 'mysql', 'postgresql', 'oracle', 'mongodb', 'database management', 'data engineering', 'data modeling', 'database design', 'nosql', 'big data', 'data warehouse', 'dbms'],
        'networking_keywords' : ['networking', 'ccna', 'network', 'cisco', 'juniper', 'aws networking', 'cloud networking', 'routing', 'switching', 'firewalls', 'protocols', 'tcp/ip', 'ipv4', 'ipv6', 'subnetting', 'wireless networking'],
        'programming_keywords': ['python', 'java', 'javascript', 'c++', 'ruby', 'php', 'swift', 'kotlin', 'go', 'r']
    }

    for skill in extracted_skills:
        for field, keywords in field_keywords.items():
            for keyword in keywords:
                if keyword.lower() in skill.lower():
                    field_scores[field] += 1

    recommended_field = max(field_scores, key=field_scores.get)

    filtered_courses = [(name, link) for name, link in course_list if recommended_field.lower() in name.lower()]
    
    # filtered_courses = []

    # for name, link in course_list:
    #     if recommended_field.lower() in name.lower():
    #         filtered_courses.append((name, link))
    # return filtered_courses


    return filtered_courses


def course_recommender(course_list, extracted_skills):
    rec_course = []
    no_of_reco = 4  # Default value
    random.shuffle(course_list)
    for c_name, c_link in course_list[:no_of_reco]:
        rec_course.append((c_name, c_link))
    return rec_course

@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        if 'file' not in request.files:
            return render_template('index.html', error="No file part")
        
        pdf_file = request.files['file']

        if pdf_file.filename == '':
            return render_template('index.html', error="No selected file")

        if pdf_file:
            save_image_path = 'D:\\clg\\Mini_project1\\personality_prediction\\templates\\' + pdf_file.filename +'.pdf'
            pdf_file.save(save_image_path)
            resume_data = ResumeParser(save_image_path).get_extracted_data()

            if resume_data:
                resume_text = pdf_reader(save_image_path)
                extracted_skills = resume_data.get('skills', [])
                reco_field = ''  
                recommended_skills = [] 
                rec_course = ''  
                connection = pymysql.connect(host='localhost', user='root', password='root', db='quiz')
                cursor = connection.cursor()
                score = 0 
                if 'Objective' in resume_text:
                    score += 20
                    resume_score = score
                # Determine candidate level
                cand_level = ''
                if resume_data['no_of_pages'] == 1:
                    cand_level = "Fresher"
                elif resume_data['no_of_pages'] == 2:
                    cand_level = "Intermediate"
                elif resume_data['no_of_pages'] >= 3:
                    cand_level = "Experienced"

                # Skills recommendation
                ai_ml_keywords = ['artificial intelligence', 'machine learning', 'deep learning', 'neural networks', 'natural language processing', 'computer vision', 'tensorflow', 'keras', 'pytorch', 'scikit-learn', 'data science', 'data mining', 'big data', 'reinforcement learning', 'unsupervised learning', 'supervised learning']
                ds_keyword = ['tensorflow','keras','pytorch','machine learning','deep Learning','flask','streamlit']
                web_keyword=['react', 'django', 'node jS', 'react js', 'php', 'laravel', 'magento', 'wordpress', 'javascript', 'angular js', 'c#', 'flask']
                android_keyword = ['android','android development','flutter','kotlin','xml','kivy']
                ios_keyword = ['ios', 'ios development', 'swift', 'cocoa', 'cocoa touch', 'xcode']
                uiux_keyword = ['ux','adobe xd','figma','zeplin','balsamiq','ui','prototyping','wireframes','storyframes','adobe photoshop','photoshop','editing','adobe illustrator','illustrator','adobe after effects','after effects','adobe premier pro','premier pro','adobe indesign','indesign','wireframe','solid','grasp','user research','user experience']
                database_keywords = ['database', 'sql', 'mysql', 'postgresql', 'oracle', 'mongodb', 'database management', 'data engineering', 'data modeling', 'database design', 'nosql', 'big data', 'data warehouse', 'dbms']
                networking_keywords = ['networking', 'ccna', 'network+', 'cisco', 'juniper', 'aws networking', 'cloud networking', 'routing', 'switching', 'firewalls', 'protocols', 'tcp/ip', 'ipv4', 'ipv6', 'subnetting', 'wireless networking']
                programming_keywords = ['python', 'java', 'javascript', 'c++', 'ruby', 'php', 'swift', 'kotlin', 'go', 'r']
                
                recommended_skills = []
                reco_field = ''
                rec_course = ''
                for i in resume_data['skills']:
                    if i.lower() in ai_ml_keywords:
                        reco_field = 'Artificial Intelligence and Machine Learning'
                        recommended_skills = ['Artificial Intelligence', 'Machine Learning', 'Deep Learning', 'Neural Networks', 'Natural Language Processing', 'Computer Vision']
                        rec_course = course_recommender(ai_ml_course, extracted_skills)
                        break
                    elif i.lower() in ds_keyword:
                        reco_field = 'Data Science'
                        recommended_skills = ['Data Visualization','Predictive Analysis','Statistical Modeling','Data Mining','Clustering & Classification','Data Analytics','Quantitative Analysis','Web Scraping','ML Algorithms','Keras','Pytorch','Probability','Scikit-learn','Tensorflow',"Flask",'Streamlit']
                        rec_course = course_recommender(ds_course, extracted_skills)
                        break

                    elif i.lower() in web_keyword:
                        reco_field = 'Web Development'
                        recommended_skills = ['React','Django','Node JS','React JS','php','laravel','Magento','wordpress','Javascript','Angular JS','c#','Flask','SDK']
                        rec_course = course_recommender(web_course, extracted_skills)
                        break

                    elif i.lower() in android_keyword:
                        reco_field = 'Android Development'
                        recommended_skills = ['Android','Android development','Flutter','Kotlin','XML','Java','Kivy','GIT','SDK','SQLite']
                        rec_course = course_recommender(android_course, extracted_skills)
                        break

                    elif i.lower() in ios_keyword:
                        reco_field = 'iOS Development'
                        recommended_skills = ['iOS', 'iOS development', 'Swift', 'Cocoa', 'Cocoa Touch', 'Xcode']
                        rec_course = course_recommender(ios_course, extracted_skills)
                        break

                    elif i.lower() in uiux_keyword:
                        reco_field = 'UI/UX Design'
                        recommended_skills = ['UI/UX Design', 'Adobe XD', 'Figma', 'Zeplin', 'Balsamiq', 'Wireframes', 'User Research']
                        rec_course = course_recommender(uiux_course, extracted_skills)
                        break
                    elif i.lower() in database_keywords:
                        reco_field = 'Database Systems' or 'DBMS'
                        recommended_skills = ['SQL', 'Database Management', 'Database Design', 'Data Modeling', 'Data Engineering']
                        rec_course = course_recommender(database_course, extracted_skills)
                        break
                    elif i.lower() in networking_keywords:
                        reco_field = 'Networking'
                        recommended_skills = ['Networking Fundamentals', 'CCNA', 'Network+', 'Cloud Networking', 'Routing', 'Switching']
                        rec_course = course_recommender(networking_course, extracted_skills)
                        break
                    elif i.lower() in programming_keywords:
                        reco_field = 'Programming Language'
                        recommended_skills = ['Python', 'Java', 'JavaScript', 'C++', 'Ruby', 'PHP', 'Swift', 'Kotlin', 'Go', 'R']
                        rec_course = course_recommender(programming_course, extracted_skills)
                        break
                # Get current date and time
                ts = time.time()
                cur_date = datetime.datetime.fromtimestamp(ts).strftime('%Y-%m-%d')
                cur_time = datetime.datetime.fromtimestamp(ts).strftime('%H:%M:%S')
                timestamp = str(cur_date + '_' + cur_time)

                sql = "INSERT INTO user_data (Name, Email_ID, resume_score, Timestamp, Page_no, Predicted_Field, User_level, Actual_skills, Recommended_skills, Recommended_courses) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)"
                val = (resume_data['name'], resume_data['email'], str(score), timestamp, str(resume_data['no_of_pages']),
                       reco_field, cand_level, str(resume_data['skills']), str(recommended_skills), str(rec_course))
                cursor.execute(sql, val)

                connection.commit()
                    
                
                return render_template('index.html', success="Resume uploaded successfully", reco_field=reco_field, recommended_skills=recommended_skills, rec_course=rec_course, actual_skills=resume_data.get('skills', []))

    return render_template('index.html')

if __name__ == "__main__":
    app.run(debug=True)