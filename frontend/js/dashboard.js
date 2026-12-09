
// ==========================================
// SMART LMS - STUDENT DASHBOARD
// ==========================================

const API_BASE_URL = "http://localhost:5000/api";

const token = sessionStorage.getItem("smartlms_token");

if (!token) {
    window.location.replace("index.html");
}

const studentName =
    sessionStorage.getItem("smartlms_name") || "Student";

document.getElementById("studentName").textContent = studentName;
document.getElementById("welcomeName").textContent = studentName;


// ==========================================
// 1. COMMON API FUNCTION
// ==========================================

async function apiRequest(url, options = {}) {
    const response = await fetch(`${API_BASE_URL}${url}`, {
        ...options,
        headers: {
            "Authorization": `Bearer ${token}`,
            ...(options.body
                ? { "Content-Type": "application/json" }
                : {}),
            ...options.headers
        }
    });

   if (!response.ok) {
        if (response.status === 401) {
            sessionStorage.clear();
            window.location.replace("index.html");
            throw new Error("Your session has expired. Please log in again.");
        }

        const errorText = await response.text();
        throw new Error(
            errorText || `Request failed (${response.status})`
        );
    }

    if (response.status === 204) {
        return null;
    }

    return response.json();
}


// ==========================================
// 2. COMMON HELPER FUNCTIONS
// ==========================================

function createText(tag, text, className = "") {
    const element = document.createElement(tag);
    element.textContent = text;

    if (className) {
        element.className = className;
    }

    return element;
}

function showMessage(panel, message) {
    panel.replaceChildren(
        createText("p", message, "placeholder-text")
    );
}


// ==========================================
// 3. LOGOUT
// ==========================================

document.getElementById("logoutButton")
    .addEventListener("click", async function () {
        try {
            await fetch(`${API_BASE_URL}/users/logout`, {
                method: "POST",
                headers: { "Authorization": `Bearer ${token}` }
            });
        } catch (error) {
            // Even if the server cannot be reached, still log out locally
        }
        sessionStorage.removeItem("smartlms_token");
        sessionStorage.removeItem("smartlms_name");
        sessionStorage.removeItem("smartlms_email");
        sessionStorage.removeItem("smartlms_role");

        window.location.replace("index.html");
    });


// ==========================================
// 4. DASHBOARD PANELS
// ==========================================

const coursesPanel = document.querySelector(
    "#courses .content-panel"
);

const quizzesPanel = document.querySelector(
    "#quizzes .content-panel"
);

const performancePanel = document.querySelector(
    "#performance .content-panel"
);

const recommendationsPanel = document.querySelector(
    "#recommendations .content-panel"
);


// ==========================================
// 5. LOAD COURSES
// ==========================================

async function loadEnrolledIds() {
    try {
        const enrollments = await apiRequest("/enrollments");
        return new Set(enrollments.map(item => item.courseId));
    } catch (error) {
        // Instructors and admins have no enrollments; still show the courses
        return new Set();
    }
}

async function toggleEnrollment(course, enrolled) {
    if (enrolled) {
        await apiRequest(`/enrollments/course/${course.id}`, {
            method: "DELETE"
        });
    } else {
        await apiRequest("/enrollments", {
            method: "POST",
            body: JSON.stringify({ courseId: course.id })
        });
    }
}

async function loadCourses() {
    showMessage(coursesPanel, "Loading courses...");
    showMessage(quizzesPanel, "Loading quizzes...");

    try {
        const courses = await apiRequest("/courses");
        const enrolledIds = await loadEnrolledIds();

        coursesPanel.replaceChildren();
        quizzesPanel.replaceChildren();

        if (!Array.isArray(courses) || courses.length === 0) {
            showMessage(coursesPanel, "No courses are available yet.");
            showMessage(quizzesPanel, "No quizzes are available yet.");
            return;
        }

        courses.forEach(course => {
            const card = document.createElement("article");
            card.className = "course-card";

            card.appendChild(
                createText("h3", course.title || "Untitled course")
            );

            card.appendChild(
                createText(
                    "p",
                    course.description || "No description available."
                )
            );

            card.appendChild(
                createText(
                    "p",
                    course.durationHours != null
                        ? `Duration: ${course.durationHours} hours`
                        : "Duration not specified"
                )
            );

            if (sessionStorage.getItem("smartlms_role") === "STUDENT") {
                let isEnrolled = enrolledIds.has(course.id);

                const enrollButton = document.createElement("button");
                enrollButton.type = "button";
                enrollButton.className = "quiz-action-button";

                const showLabel = () => {
                    enrollButton.textContent = isEnrolled
                        ? "Enrolled (click to leave)"
                        : "Enroll";
                };
                showLabel();

                enrollButton.addEventListener("click", async () => {
                    enrollButton.disabled = true;

                    try {
                        await toggleEnrollment(course, isEnrolled);
                        isEnrolled = !isEnrolled;
                        showLabel();
                    } catch (error) {
                        console.error("Enrollment error:", error);
                        alert("Could not update your enrollment. Please try again.");
                    } finally {
                        enrollButton.disabled = false;
                    }
                });

                card.appendChild(enrollButton);
            }

            coursesPanel.appendChild(card);
        });

        await loadQuizzes(courses);

    } catch (error) {
        console.error("Course loading error:", error);

        showMessage(
            coursesPanel,
            "Could not load courses. Please refresh the page."
        );

        showMessage(
            quizzesPanel,
            "Could not load quizzes. Please refresh the page."
        );
    }
}


// ==========================================
// 6. LOAD QUIZZES
// ==========================================

async function loadQuizzes(courses) {
    quizzesPanel.replaceChildren();

    const results = await Promise.allSettled(
        courses.map(async course => {
            const quizzes = await apiRequest(
                `/quizzes/course/${course.id}`
            );

            return {
                course,
                quizzes: Array.isArray(quizzes) ? quizzes : []
            };
        })
    );

    let quizCount = 0;
    let failedCount = 0;

    results.forEach(result => {
        if (result.status === "rejected") {
            failedCount++;
            console.error("Quiz loading error:", result.reason);
            return;
        }

        const { course, quizzes } = result.value;

        quizzes.forEach(quiz => {
            quizCount++;

            const card = document.createElement("article");
            card.className = "course-card";

            card.appendChild(
                createText("h3", quiz.title || "Untitled quiz")
            );

            card.appendChild(
                createText(
                    "p",
                    `Course: ${course.title || "Course"}`
                )
            );

            card.appendChild(
                createText(
                    "p",
                    quiz.description || "Test your understanding of this course."
                )
            );

            card.appendChild(
                createText(
                    "p",
                    `Pass percentage: ${quiz.passPercentage ?? 50}%`
                )
            );

            const startButton = createText(
                "button",
                "Start Quiz",
                "quiz-action-button"
            );

            startButton.type = "button";

            startButton.addEventListener("click", () => {
                startQuiz(quiz, card);
            });

            card.appendChild(startButton);
            quizzesPanel.appendChild(card);
        });
    });

    if (quizCount === 0 && failedCount === 0) {
        showMessage(
            quizzesPanel,
            "No quizzes are available for these courses yet."
        );
    } else if (quizCount === 0 && failedCount > 0) {
        showMessage(
            quizzesPanel,
            "Could not load quizzes. Check your login and backend."
        );
    } else if (failedCount > 0) {
        quizzesPanel.appendChild(
            createText(
                "p",
                "Some courses' quizzes could not be loaded."
            )
        );
    }
}


// ==========================================
// 7. LOAD QUESTIONS AND OPTIONS
// ==========================================

async function startQuiz(quiz, card) {
    const startButton = card.querySelector("button");

    if (startButton) {
        startButton.disabled = true;
        startButton.textContent = "Loading...";
    }

    try {
        const questions = await apiRequest(
            `/questions/quiz/${quiz.id}`
        );

        if (!Array.isArray(questions) || questions.length === 0) {
            showMessage(card, "No questions are available for this quiz.");
            return;
        }

        const questionsWithOptions = await Promise.all(
            questions.map(async question => {
                const options = await apiRequest(
                    `/options/question/${question.id}`
                );

                return {
                    ...question,
                    options: Array.isArray(options) ? options : []
                };
            })
        );

        renderQuizForm(quiz, questionsWithOptions, card);

    } catch (error) {
        console.error("Question loading error:", error);

        showMessage(
            card,
            "Could not load quiz questions. Please try again."
        );

        const retryButton = createText(
            "button",
            "Try Again",
            "quiz-action-button"
        );

        retryButton.type = "button";
        retryButton.addEventListener("click", () => {
            startQuiz(quiz, card);
        });

        card.appendChild(retryButton);
    }
}


// ==========================================
// 8. DISPLAY QUIZ FORM
// ==========================================

function renderQuizForm(quiz, questions, card) {
    card.replaceChildren();

    const heading = createText(
        "h3",
        quiz.title || "Quiz"
    );

    const instruction = createText(
        "p",
        "Select one answer for every question and submit your quiz."
    );

    const form = document.createElement("form");
    form.className = "quiz-form";

    questions.forEach((question, index) => {
        const questionBox = document.createElement("fieldset");
        questionBox.className = "quiz-question";

        const legend = createText(
            "legend",
            `${index + 1}. ${question.questionText || "Question"}`
        );

        questionBox.appendChild(legend);

        question.options.forEach(option => {
            const label = document.createElement("label");
            label.className = "quiz-option";

            const radio = document.createElement("input");
            radio.type = "radio";
            radio.name = `question-${question.id}`;
            radio.value = option.id;
            radio.required = true;

            const optionText = document.createTextNode(
                ` ${option.optionText || "Option"}`
            );

            label.append(radio, optionText);
            questionBox.appendChild(label);
        });

        if (question.options.length === 0) {
            questionBox.appendChild(
                createText("p", "No options are available for this question.")
            );
        }

        form.appendChild(questionBox);
    });

    const submitButton = createText(
        "button",
        "Submit Quiz",
        "quiz-action-button"
    );

    submitButton.type = "submit";

    const cancelButton = createText(
        "button",
        "Cancel Quiz",
        "quiz-action-button"
    );

    cancelButton.type = "button";

    cancelButton.addEventListener("click", () => {
        loadCourses();
    });

    const message = createText("p", "", "quiz-message");

    form.append(submitButton, cancelButton, message);
    card.append(heading, instruction, form);

    form.addEventListener("submit", async event => {
        event.preventDefault();

        const answers = [];

        for (const question of questions) {
            const selected = form.querySelector(
                `input[name="question-${question.id}"]:checked`
            );

            if (!selected) {
                message.textContent =
                    "Please answer every question before submitting.";
                return;
            }

            answers.push({
                questionId: question.id,
                selectedOptionId: Number(selected.value)
            });
        }

        submitButton.disabled = true;
        submitButton.textContent = "Submitting...";
        message.textContent = "";

        try {
            const result = await apiRequest(
                "/quiz-submissions",
                {
                    method: "POST",
                    body: JSON.stringify({
                        quizId: quiz.id,
                        answers: answers
                    })
                }
            );

            showQuizResult(quiz, result, card);

            // Refresh performance after quiz submission
            await loadTopicPerformance();

            // Generate and display new recommendations
            await generateRecommendations();

        } catch (error) {
            console.error("Quiz submission error:", error);

            message.textContent =
                "Could not submit the quiz. Please try again.";

            submitButton.disabled = false;
            submitButton.textContent = "Submit Quiz";
        }
    });
}


// ==========================================
// 9. TOPIC-WISE PERFORMANCE
// ==========================================

async function loadTopicPerformance() {
    showMessage(
        performancePanel,
        "Loading topic performance..."
    );

    try {
        const performances = await apiRequest("/topic-performance");

        performancePanel.replaceChildren();

        if (!Array.isArray(performances) || performances.length === 0) {
            showMessage(
                performancePanel,
                "No topic performance available. Attempt a quiz first."
            );
            return;
        }

        for (const item of performances) {
            const topicId = item.topicId ?? item.topic?.id;

            let topicName = item.topic?.name || "Topic";

            if (topicId != null && !item.topic?.name) {
                try {
                    const topic = await apiRequest(`/topics/${topicId}`);
                    topicName = topic.name || topicName;
                } catch (error) {
                    console.error("Topic loading error:", error);
                }
            }

            const card = document.createElement("article");
            card.className = "course-card";

            card.appendChild(
                createText("h3", topicName)
            );

            card.appendChild(
                createText(
                    "p",
                    `Total Questions: ${item.totalQuestions ?? 0}`
                )
            );

            card.appendChild(
                createText(
                    "p",
                    `Correct Answers: ${item.correctAnswers ?? 0}`
                )
            );

            const percentage = Number(item.scorePercentage ?? 0);

            card.appendChild(
                createText(
                    "p",
                    `Performance: ${percentage.toFixed(2)}%`
                )
            );

            card.appendChild(
                createText(
                    "p",
                    `Status: ${
                        item.performanceStatus ??
                        item.status ??
                        "Not available"
                    }`
                )
            );

            performancePanel.appendChild(card);
        }

    } catch (error) {
        console.error("Performance loading error:", error);

        showMessage(
            performancePanel,
            "Could not load topic performance."
        );
    }
}


// ==========================================
// 10. PERSONALIZED RECOMMENDATIONS
// ==========================================

async function loadRecommendations() {
    showMessage(
        recommendationsPanel,
        "Loading recommendations..."
    );

    try {
        const recommendations = await apiRequest("/recommendations");

        recommendationsPanel.replaceChildren();

        if (
            !Array.isArray(recommendations) ||
            recommendations.length === 0
        ) {
            showMessage(
                recommendationsPanel,
                "No recommendations available yet. Attempt a quiz first."
            );
            return;
        }

        recommendations.forEach(recommendation => {
            const card = document.createElement("article");
            card.className = "course-card";

            const lesson = recommendation.lesson;

            card.appendChild(
                createText(
                    "h3",
                    (typeof lesson === "string" ? lesson : lesson?.title) || "Recommended Lesson"
                )
            );

            card.appendChild(
                createText(
                    "p",
                    recommendation.reason ||
                    "Improve your understanding of this topic."
                )
            );

            card.appendChild(
                createText(
                    "p",
                    `Suggested Activity: ${
                        recommendation.recommendationTest ||
                        "Revise the lesson and practise again."
                    }`
                )
            );

            card.appendChild(
                createText(
                    "p",
                    recommendation.completed
                        ? "Status: Completed"
                        : "Status: Pending"
                )
            );

            recommendationsPanel.appendChild(card);
        });

    } catch (error) {
        console.error("Recommendation loading error:", error);

        showMessage(
            recommendationsPanel,
            "Could not load recommendations."
        );
    }
}


// ==========================================
// 11. GENERATE RECOMMENDATIONS
// ==========================================

async function generateRecommendations() {
    try {
        await apiRequest("/recommendations/generate", {
            method: "POST"
        });

        await loadRecommendations();

    } catch (error) {
        console.error("Recommendation generation error:", error);

        showMessage(
            recommendationsPanel,
            "Could not generate recommendations."
        );
    }
}


// ==========================================
// 12. DISPLAY QUIZ RESULT
// ==========================================

function showQuizResult(quiz, result, card) {
    card.replaceChildren();

    card.appendChild(
        createText("h3", "Quiz Result")
    );

    card.appendChild(
        createText("p", `Quiz: ${quiz.title || "Quiz"}`)
    );

    card.appendChild(
        createText(
            "p",
            `Score: ${result.score ?? "N/A"}`
        )
    );

    const percentage = Number(result.percentage);

    card.appendChild(
        createText(
            "p",
            `Percentage: ${
                Number.isFinite(percentage)
                    ? percentage.toFixed(2) + "%"
                    : "N/A"
            }`
        )
    );

    if (Number.isFinite(percentage)) {
        const passPercentage = Number(quiz.passPercentage ?? 50);

        card.appendChild(
            createText(
                "p",
                percentage >= passPercentage
                    ? "Congratulations! You passed the quiz."
                    : "Keep practising and try to improve your score."
            )
        );
    }

    card.appendChild(
        createText(
            "p",
            "Your topic performance and recommendations are updated by SmartLMS."
        )
    );

    const backButton = createText(
        "button",
        "Back to Quiz Center",
        "quiz-action-button"
    );

    backButton.type = "button";

    backButton.addEventListener("click", () => {
        loadCourses();
    });

    card.appendChild(backButton);
}


// ==========================================
// 13. START DASHBOARD
// ==========================================

loadCourses();
loadTopicPerformance();
generateRecommendations();
