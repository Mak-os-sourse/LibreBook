import BaseApi from "./baseApi.js";
import ApiClient from "./client.js";

class BookApi extends BaseApi {
    constructor() {
        super("/book/");
    }

    async updateImage(bookId, image) {
        const data = new FormData();
        data.append("book_id", bookId);
        data.append("file", image);
        return await ApiClient.post(`${this.url}update-image`, data);
    }

    async updateDocument(bookId, document) {
        const data = new FormData();
        data.append("book_id", bookId);
        data.append("file", document);
        return await ApiClient.post(`${this.url}update-document`, data);
    }
}

export default new BookApi();
