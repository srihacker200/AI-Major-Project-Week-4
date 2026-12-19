from pathlib import Path

from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate, Spacer


OUTPUT_DIR = Path(__file__).resolve().parent / "sample_documents"
OUTPUT_DIR.mkdir(exist_ok=True)


DOCUMENTS = {
    "foundations_of_ai.pdf": [
        """Foundations of Artificial Intelligence

Artificial intelligence, or AI, is the field that studies systems which can perform tasks associated with human intelligence. These tasks include learning, reasoning, perception, and natural language understanding. The purpose of AI is not only to imitate human behavior but also to solve problems efficiently and reliably.

Machine learning is a subset of AI. It learns patterns from data instead of relying only on explicitly written rules. Deep learning is a subset of machine learning that uses multilayer neural networks. Neural networks contain connected nodes called neurons and learn through optimization of numerical parameters.

A useful AI system should be accurate, transparent, fair, and safe. Accuracy measures correct outcomes, while transparency helps users understand decisions. Fairness requires careful attention to bias, and safety requires testing and controlled deployment.""",
    ],
    "machine_learning_basics.pdf": [
        """Machine Learning Basics

Machine learning is divided into supervised, unsupervised, and reinforcement learning. Supervised learning uses labeled examples. A training dataset contains input features and expected outputs. A model learns a function that maps features to outputs.

A classification model predicts a category, while a regression model predicts a continuous number. Accuracy is a classification metric. Regression uses metrics such as mean absolute error and mean squared error. A validation set estimates performance on data that the model did not use during training.

Overfitting occurs when a model memorizes training data and performs poorly on new data. Underfitting occurs when a model is too simple to capture patterns. Regularization and cross-validation can improve generalization. Hyperparameters control training behavior and must be selected carefully.""",
    ],
    "data_science_workflow.pdf": [
        """Data Science Workflow

A data science project begins by defining a clear question and identifying relevant data. The data collection stage gathers observations from reliable sources. Data preparation cleans values, handles missing entries, removes duplicates, and converts variables into a usable format.

Exploratory data analysis identifies patterns and outliers. Visualization is useful for understanding distributions and relationships. Feature engineering creates informative inputs from raw data. A model is then trained, validated, and evaluated against a baseline.

Deployment places a working model into an application or service. Monitoring checks data drift, errors, and performance changes. Documentation records assumptions, limitations, data sources, and reproduction steps. A complete workflow is repeatable and improves through feedback.""",
    ],
}


def create_pdf(filename, pages):
    output = OUTPUT_DIR / filename
    document = SimpleDocTemplate(str(output), pagesize=letter)
    styles = getSampleStyleSheet()
    story = []

    for page_index, page in enumerate(pages):
        for paragraph in page.split("\n\n"):
            story.append(Paragraph(paragraph.replace("\n", "<br/>"), styles["BodyText"]))
            story.append(Spacer(1, 10))
        if page_index < len(pages) - 1:
            story.append(PageBreak())

    document.build(story)
    print(output)


for name, pages in DOCUMENTS.items():
    create_pdf(name, pages)
