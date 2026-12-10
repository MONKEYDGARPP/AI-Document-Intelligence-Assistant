
/* =========================================
   1. GET HTML ELEMENTS
========================================= */

const pdfFile = document.getElementById("pdfFile");
const dropZone = document.getElementById("dropZone");

const uploadBtn = document.getElementById("uploadBtn");
const uploadStatus = document.getElementById("uploadStatus");

const selectedFile = document.getElementById("selectedFile");
const selectedFileName = document.getElementById("selectedFileName");
const selectedFileSize = document.getElementById("selectedFileSize");

const documentInfo = document.getElementById("documentInfo");
const documentName = document.getElementById("documentName");
const documentPages = document.getElementById("documentPages");
const documentChunks = document.getElementById("documentChunks");
const documentStatus = document.getElementById("documentStatus");

const questionInput = document.getElementById("questionInput");
const sendBtn = document.getElementById("sendBtn");
const questionStatus = document.getElementById("questionStatus");

const chatMessages = document.getElementById("chatMessages");


/* =========================================
   2. APPLICATION STATE
========================================= */

let selectedPdf = null;
let documentUploaded = false;

const MAX_FILE_SIZE = 10 * 1024 * 1024;


/* =========================================
   3. FILE SIZE FORMATTER
========================================= */

function formatFileSize(bytes) {

    if (bytes < 1024) {
        return bytes + " B";
    }

    if (bytes < 1024 * 1024) {
        return (bytes / 1024).toFixed(2) + " KB";
    }

    return (bytes / (1024 * 1024)).toFixed(2) + " MB";
}


/* =========================================
   4. VALIDATE PDF
========================================= */

function validatePdf(file) {

    if (!file) {
        return "Please select a PDF file.";
    }

    const isPdf =
        file.type === "application/pdf" ||
        file.name.toLowerCase().endsWith(".pdf");

    if (!isPdf || !file.name.toLowerCase().endsWith(".pdf")) {
        return "Only PDF files are supported.";
    }

    if (file.size === 0) {
        return "The selected PDF is empty.";
    }

    if (file.size > MAX_FILE_SIZE) {
        return "PDF must be 10 MB or smaller.";
    }

    return null;
}


/* =========================================
   5. DISPLAY SELECTED PDF
========================================= */

function handleFileSelection(file) {

    const error = validatePdf(file);

    if (error) {

        selectedPdf = null;

        selectedFileName.textContent = "No document selected";
        selectedFileSize.textContent = "Select a PDF file";

        uploadStatus.textContent = error;

        documentUploaded = false;
        documentInfo.hidden = true;

        return;
    }

    selectedPdf = file;

    selectedFileName.textContent = file.name;

    selectedFileSize.textContent =
        formatFileSize(file.size);

    uploadStatus.textContent = "";

    // A newly selected PDF must be uploaded before asking questions.
    documentUploaded = false;
    documentInfo.hidden = true;

    documentStatus.textContent = "Not uploaded";

}


/* =========================================
   6. FILE INPUT EVENT
========================================= */

pdfFile.addEventListener("change", () => {

    const file = pdfFile.files[0];

    if (file) {
        handleFileSelection(file);
    }

});


/* =========================================
   7. DRAG AND DROP EVENTS
========================================= */

dropZone.addEventListener("dragover", (event) => {

    event.preventDefault();

    dropZone.classList.add("drag-active");

});


dropZone.addEventListener("dragleave", (event) => {

    event.preventDefault();

    dropZone.classList.remove("drag-active");

});


dropZone.addEventListener("drop", (event) => {

    event.preventDefault();

    dropZone.classList.remove("drag-active");

    const file = event.dataTransfer.files[0];

    if (!file) {
        return;
    }

    // Keep the native file input synchronized.
    const dataTransfer = new DataTransfer();

    dataTransfer.items.add(file);

    pdfFile.files = dataTransfer.files;

    handleFileSelection(file);

});


/* =========================================
   8. ADD CHAT MESSAGE
========================================= */

function addMessage(text, sender, sources = []) {

    // Remove welcome screen when conversation starts.
    const welcomeMessage =
        chatMessages.querySelector(".welcome-message");

    if (welcomeMessage) {
        welcomeMessage.remove();
    }

    const message = document.createElement("div");

    message.className = `message ${sender}`;

    message.textContent = text;


    // Display retrieved sources.
    if (sources.length > 0) {

        const sourceContainer = document.createElement("div");

        sourceContainer.className = "sources";

        const heading = document.createElement("strong");

        heading.textContent = "Retrieved Sources";

        sourceContainer.appendChild(heading);


        sources.forEach((source) => {

            const item = document.createElement("div");

            item.className = "source-item";

            const pageNumber = source.page_number ?? "Unknown";

            const similarity =
                typeof source.similarity === "number"
                    ? source.similarity.toFixed(4)
                    : "N/A";

            item.textContent =
                `Page ${pageNumber} | Similarity: ${similarity}\n` +
                source.text;

            sourceContainer.appendChild(item);

        });

        message.appendChild(sourceContainer);

    }


    chatMessages.appendChild(message);

    chatMessages.scrollTop = chatMessages.scrollHeight;

}


/* =========================================
   9. UPLOAD PDF
========================================= */

uploadBtn.addEventListener("click", async () => {

    if (!selectedPdf) {

        uploadStatus.textContent =
            "Please select a PDF before uploading.";

        return;
    }

    const error = validatePdf(selectedPdf);

    if (error) {

        uploadStatus.textContent = error;

        return;
    }


    const formData = new FormData();

    formData.append("file", selectedPdf);


    uploadBtn.disabled = true;

    uploadBtn.textContent = "Processing...";

    uploadStatus.textContent =
        "Uploading and processing your document. Please wait...";


    documentUploaded = false;


    try {

        const response = await fetch("/upload", {

            method: "POST",

            body: formData

        });


        const result = await response.json();


        if (!response.ok) {

            throw new Error(
                result.error || "Document upload failed."
            );

        }


        // Document successfully uploaded.
        documentUploaded = true;


        // Update document information.
        documentName.textContent = result.filename;

        documentPages.textContent = result.pages;

        documentChunks.textContent = result.chunks;

        documentStatus.textContent = "Processed";


        documentInfo.hidden = false;


        uploadStatus.textContent =
            "Document uploaded and processed successfully!";


        addMessage(
            `Your document "${result.filename}" is ready. You can now ask questions.`,
            "assistant"
        );


    } catch (error) {

        uploadStatus.textContent = error.message;

        documentUploaded = false;

    } finally {

        uploadBtn.disabled = false;

        uploadBtn.textContent = "Upload and Process";

    }

});


/* =========================================
   10. ASK QUESTION
========================================= */

async function askQuestion() {

    const question = questionInput.value.trim();


    if (!question) {

        questionStatus.textContent =
            "Please enter a question.";

        return;
    }


    if (!documentUploaded) {

        questionStatus.textContent =
            "Please upload a PDF first.";

        return;
    }


    addMessage(question, "user");

    questionInput.value = "";

    sendBtn.disabled = true;

    questionStatus.textContent =
        "AI is analyzing your document...";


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

            throw new Error(
                result.error || "Unable to process your question."
            );

        }


        // Display AI answer and retrieved sources.
        addMessage(
            result.answer,
            "assistant",
            result.sources || []
        );


        questionStatus.textContent =
            "Answer generated successfully.";


    } catch (error) {

        addMessage(
            "Sorry, something went wrong: " + error.message,
            "assistant"
        );

        questionStatus.textContent =
            "Request failed. Please try again.";

    } finally {

        sendBtn.disabled = false;

        questionInput.focus();

    }

}


/* =========================================
   11. SEND BUTTON EVENT
========================================= */

sendBtn.addEventListener("click", askQuestion);


/* =========================================
   12. ENTER KEY EVENT
========================================= */

questionInput.addEventListener("keydown", (event) => {

    if (event.key === "Enter") {

        askQuestion();

    }

});
