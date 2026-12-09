
const pdfFile = document.getElementById("pdfFile");
const uploadBtn = document.getElementById("uploadBtn");
const uploadStatus = document.getElementById("uploadStatus");

const questionInput = document.getElementById("questionInput");
const sendBtn = document.getElementById("sendBtn");
const questionStatus = document.getElementById("questionStatus");

const chatMessages = document.getElementById("chatMessages");

let documentUploaded = false;


// Display a message in the chat
function addMessage(text, sender, sources = []) {

    const message = document.createElement("div");
    message.className = `message ${sender}`;
    message.textContent = text;

    if (sources.length > 0) {

        const sourceContainer = document.createElement("div");
        sourceContainer.className = "sources";

        const heading = document.createElement("strong");
        heading.textContent = "Retrieved sources";
        sourceContainer.appendChild(heading);

        sources.forEach((source) => {

            const item = document.createElement("div");
            item.className = "source-item";

            item.textContent =
                `Page ${source.page_number} | ` +
                `Similarity: ${source.similarity}\n` +
                source.text;

            sourceContainer.appendChild(item);
        });

        message.appendChild(sourceContainer);
    }

    chatMessages.appendChild(message);

    chatMessages.scrollTop = chatMessages.scrollHeight;
}


// Upload a PDF
uploadBtn.addEventListener("click", async () => {

    const file = pdfFile.files[0];

    if (!file) {
        uploadStatus.textContent = "Please select a PDF first.";
        return;
    }

    const formData = new FormData();
    formData.append("file", file);

    uploadBtn.disabled = true;
    uploadStatus.textContent = "Processing your PDF...";

    try {

        const response = await fetch("/upload", {
            method: "POST",
            body: formData
        });

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.error || "Upload failed.");
        }

        documentUploaded = true;

        uploadStatus.textContent =
            `Uploaded successfully! Pages: ${result.pages}, ` +
            `Chunks: ${result.chunks}`;

        addMessage(
            `Document "${result.filename}" is ready. You can ask questions now.`,
            "assistant"
        );

    } catch (error) {

        uploadStatus.textContent = error.message;

    } finally {

        uploadBtn.disabled = false;
    }
});


// Ask a question
async function askQuestion() {

    const question = questionInput.value.trim();

    if (!question) {
        questionStatus.textContent = "Please enter a question.";
        return;
    }

    if (!documentUploaded) {
        questionStatus.textContent = "Please upload a PDF first.";
        return;
    }

    addMessage(question, "user");

    questionInput.value = "";
    sendBtn.disabled = true;
    questionStatus.textContent = "AI is thinking...";

    try {

        const response = await fetch("/ask", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                question: question
            })
        });

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.error || "Question failed.");
        }

        addMessage(
            result.answer,
            "assistant",
            result.sources || []
        );

        questionStatus.textContent = "";

    } catch (error) {

        addMessage(error.message, "assistant");
        questionStatus.textContent = "Request failed.";

    } finally {

        sendBtn.disabled = false;
    }
}


sendBtn.addEventListener("click", askQuestion);


questionInput.addEventListener("keydown", (event) => {

    if (event.key === "Enter") {
        askQuestion();
    }
});

