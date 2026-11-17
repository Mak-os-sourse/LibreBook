import BookApi from "../api/bookApi.js";

const bookForm = document.querySelector("#BookForm");
bookForm.addEventListener("submit", addBook);

function showError(message) {
    document.querySelector("#AddBookInfo").innerHTML =
        `<div class="alert alert-danger pt-2" role="alert">${message}</div>`;
}

/**
 * @param {Event} event
 */
async function addBook(event) {
    event.preventDefault();
    const data = new FormData(bookForm);

    let book;
    try {
        book = await BookApi.create({
            name: data.get("name"),
            description: data.get("description"),
            author: data.get("author"),
        });
    } catch {
        showError("Could not reach the server. Please try again.");
        return;
    }

    if (book.status !== 201) {
        showError(
            "Could not create the book. Check the title and description."
        );
        return;
    }

    const documentFile = data.get("document");
    const imageFile = data.get("photo");
    let hasUploadError = false;

    try {
        if (documentFile && documentFile.size > 0) {
            const response = await BookApi.updateDocument(
                book.data.id,
                documentFile
            );
            hasUploadError ||= response.status !== 200;
        }
        if (imageFile && imageFile.size > 0) {
            const response = await BookApi.updateImage(book.data.id, imageFile);
            hasUploadError ||= response.status !== 200;
        }
    } catch {
        hasUploadError = true;
    }

    if (hasUploadError) {
        try {
            await BookApi.delete(book.data.id);
        } catch {}
        showError(
            "The cover must be PNG, JPEG or WebP, and the document must be PDF."
        );
        return;
    }

    location.assign("/");
}
