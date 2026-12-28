"""Generate the starter 100-question, 200-response evaluation dataset."""

import csv
from pathlib import Path


QUESTION_BANK = {
    "General Knowledge": [
        ("What is the capital of Australia?", "Canberra."),
        ("What is the capital of Canada?", "Ottawa."),
        ("What is the largest ocean on Earth?", "The Pacific Ocean."),
        ("How many continents are commonly recognized?", "Seven."),
        ("What language is primarily used for code in Python?", "Python source code."),
        ("Which planet is known as the Red Planet?", "Mars."),
        ("What is the largest mammal?", "The blue whale."),
        ("Who wrote Romeo and Juliet?", "William Shakespeare."),
        ("What gas do plants absorb from the atmosphere?", "Carbon dioxide."),
        ("How many days are in a leap year?", "366."),
        ("What is the currency of Japan?", "The Japanese yen."),
        ("Which organ pumps blood around the body?", "The heart."),
        ("What is the freezing point of water at standard pressure?", "0 degrees Celsius."),
        ("Which continent contains Egypt?", "Africa."),
        ("What is H2O commonly called?", "Water."),
        ("Which instrument measures temperature?", "A thermometer."),
        ("What is the main language spoken in Brazil?", "Portuguese."),
        ("Which force attracts objects toward Earth?", "Gravity."),
        ("How many hours are in a day?", "24."),
        ("What is the closest star to Earth?", "The Sun."),
    ],
    "Mathematics": [
        ("What is 12 times 8?", "96."),
        ("What is 15 percent of 200?", "30."),
        ("What is the square root of 144?", "12."),
        ("What is 2 raised to the power of 5?", "32."),
        ("What is the sum of the angles in a triangle?", "180 degrees."),
        ("What is a prime number?", "A positive integer greater than 1 with exactly two positive divisors."),
        ("What is 100 divided by 4?", "25."),
        ("What is 7 squared?", "49."),
        ("What is the area of a rectangle with sides 5 and 8?", "40 square units."),
        ("What is the perimeter of a square with side length 6?", "24 units."),
        ("What is 3.5 plus 2.5?", "6."),
        ("What is the reciprocal of 4?", "1/4."),
        ("What is the median of 1, 3, 5, 7, 9?", "5."),
        ("What is the mean of 2, 4, 6?", "4."),
        ("What is 25 percent as a decimal?", "0.25."),
        ("What is the volume of a cube with side length 3?", "27 cubic units."),
        ("What is 81 divided by 9?", "9."),
        ("What is an even number?", "An integer divisible by 2."),
        ("What is the value of pi to two decimal places?", "3.14."),
        ("What is 10 factorial?", "3628800."),
    ],
    "Programming": [
        ("What is Python?", "A high-level, general-purpose programming language."),
        ("What does SQL stand for?", "Structured Query Language."),
        ("What is a variable in programming?", "A named storage location for a value."),
        ("What is a loop?", "A control structure that repeats a block of code."),
        ("What is a function?", "A reusable named block of code."),
        ("What is a list in Python?", "An ordered, mutable collection."),
        ("What does HTML stand for?", "HyperText Markup Language."),
        ("What is CSS used for?", "Styling and layout of web pages."),
        ("What is Git?", "A distributed version control system."),
        ("What is an API?", "An interface that allows software components to communicate."),
        ("What is a syntax error?", "An error caused by invalid source-code grammar."),
        ("What is an infinite loop?", "A loop that does not terminate without external interruption."),
        ("What is a dictionary in Python?", "A collection of key-value pairs."),
        ("What is debugging?", "Finding and removing defects from software."),
        ("What is JSON?", "A lightweight text format for structured data."),
        ("What is a Boolean?", "A value that is True or False."),
        ("What is an exception?", "An event that interrupts normal program execution."),
        ("What does a return statement do?", "Returns a value from a function."),
        ("What is object-oriented programming?", "A paradigm based on objects containing data and behavior."),
        ("What is an INNER JOIN?", "A SQL join that returns rows with matching values in both tables."),
    ],
    "Science": [
        ("What is photosynthesis?", "The process plants use to convert light energy into chemical energy."),
        ("What is Newton's first law?", "An object remains at rest or in uniform motion unless acted on by a net force."),
        ("What is DNA?", "The molecule that carries genetic instructions."),
        ("What is evaporation?", "The change of a liquid into vapor."),
        ("What is an atom?", "The smallest unit of an element that retains its chemical properties."),
        ("What gas makes up most of Earth's atmosphere?", "Nitrogen."),
        ("What is speed?", "Distance traveled per unit of time."),
        ("What is a chemical reaction?", "A process that rearranges atoms into different substances."),
        ("What is the pH scale used for?", "Indicating acidity or alkalinity."),
        ("What is mitosis?", "A process of cell division producing genetically similar cells."),
        ("What is an ecosystem?", "A community of organisms interacting with its environment."),
        ("What is the center of an atom called?", "The nucleus."),
        ("What is a conductor?", "A material that allows electric current or heat to flow readily."),
        ("What is kinetic energy?", "Energy due to motion."),
        ("What is the boiling point of water at standard pressure?", "100 degrees Celsius."),
        ("What is a renewable resource?", "A resource that can replenish on a human timescale."),
        ("What is the periodic table?", "A table organizing elements by atomic number and properties."),
        ("What is a cell?", "The basic structural and functional unit of living organisms."),
        ("What is momentum?", "The product of mass and velocity."),
        ("What is an acid?", "A substance that donates protons or increases hydrogen ion concentration."),
    ],
    "Data Science": [
        ("What is supervised learning?", "Learning from labeled examples to predict outcomes."),
        ("What is overfitting?", "When a model fits training data too closely and generalizes poorly."),
        ("What is a training dataset?", "Data used to fit a machine learning model."),
        ("What is a test dataset?", "Data held out to evaluate model performance."),
        ("What is classification?", "Predicting a categorical label."),
        ("What is regression?", "Predicting a continuous numerical value."),
        ("What is a missing value?", "An absent or unrecorded observation."),
        ("What is a feature?", "An input variable used by a model."),
        ("What is a label?", "The target value associated with an observation."),
        ("What is accuracy?", "The fraction of predictions that are correct."),
        ("What is data normalization?", "Rescaling values into a comparable range."),
        ("What is cross-validation?", "Repeatedly splitting data into training and validation folds."),
        ("What is a data outlier?", "An observation that differs unusually from other observations."),
        ("What is clustering?", "Grouping similar observations without predefined labels."),
        ("What is precision?", "The fraction of positive predictions that are correct."),
        ("What is recall?", "The fraction of actual positives that are found."),
        ("What is a confusion matrix?", "A table comparing predicted and actual classes."),
        ("What is a decision tree?", "A model that makes predictions through branching rules."),
        ("What is a histogram?", "A chart showing frequencies in data bins."),
        ("What is feature engineering?", "Creating or transforming inputs to improve model performance."),
    ],
}


def generate_dataset(output_dir: Path) -> tuple[int, int]:
    raw_dir = output_dir / "raw"
    raw_dir.mkdir(parents=True, exist_ok=True)

    questions_path = raw_dir / "questions.csv"
    responses_path = raw_dir / "responses.csv"
    questions = []
    responses = []
    question_number = 1

    for category, entries in QUESTION_BANK.items():
        for question, reference_answer in entries:
            question_id = f"Q{question_number:03d}"
            questions.append({
                "question_id": question_id,
                "question": question,
                "reference_answer": reference_answer,
                "category": category,
            })

            correct_id = f"R{question_number * 2 - 1:03d}"
            responses.append({
                "response_id": correct_id,
                "question_id": question_id,
                "generated_response": reference_answer,
                "model_name": "starter_dataset",
                "response_type": "correct",
            })

            variant_id = f"R{question_number * 2:03d}"
            if question_number % 2 == 0:
                generated = f"This topic is not fully covered because a key detail is missing: {reference_answer}"
                response_type = "incomplete"
            else:
                generated = f"This answer is uncertain and may be incorrect; it is unrelated to {question}"
                response_type = "incorrect"
            responses.append({
                "response_id": variant_id,
                "question_id": question_id,
                "generated_response": generated,
                "model_name": "starter_dataset",
                "response_type": response_type,
            })
            question_number += 1

    with questions_path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=["question_id", "question", "reference_answer", "category"],
        )
        writer.writeheader()
        writer.writerows(questions)

    with responses_path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=["response_id", "question_id", "generated_response", "model_name", "response_type"],
        )
        writer.writeheader()
        writer.writerows(responses)

    return len(questions), len(responses)


if __name__ == "__main__":
    project_root = Path(__file__).resolve().parents[2]
    question_count, response_count = generate_dataset(project_root / "data")
    print(f"Generated {question_count} questions and {response_count} responses.")
