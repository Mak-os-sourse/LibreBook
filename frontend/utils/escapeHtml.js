const HTML_ESCAPES = {
    "&": "&amp;",
    "<": "&lt;",
    ">": "&gt;",
    '"': "&quot;",
    "'": "&#039;",
};

/**
 * Экранирует текст перед вставкой через innerHTML.
 * @param {unknown} value
 * @returns {string}
 */
export default function escapeHtml(value) {
    return String(value ?? "").replaceAll(
        /[&<>"']/g,
        (character) => HTML_ESCAPES[character]
    );
}
