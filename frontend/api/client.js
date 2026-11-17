/* eslint-disable unicorn/no-top-level-side-effects */
import axios from "axios";

const ApiClient = axios.create({
    validateStatus: (status) => status < 500,
    baseURL: "api/",
});

ApiClient.interceptors.request.use((config) => {
    const token = localStorage.getItem("token");

    if (token) {
        config.headers.set("Authorization", `Bearer ${token}`);
    }
    return config;
});

async function refreshAccessToken() {
    try {
        const response = await axios.post("api/user/update-token", undefined, {
            withCredentials: true,
            validateStatus: (status) => status < 500,
        });
        if (response.status !== 200) {
            return false;
        }
        localStorage.setItem("token", response.data.access_token);
        return true;
    } catch {
        return false;
    }
}

ApiClient.interceptors.response.use(
    async (response) => {
        const { config } = response;
        const hasToken = localStorage.getItem("token") !== null;
        const isAuthRequest = /user\/(login|regist|update-token)/.test(
            config.url ?? ""
        );

        if (
            !isAuthRequest &&
            hasToken &&
            response.status === 401 &&
            !config._retry
        ) {
            config._retry = true;
            const refreshed = await refreshAccessToken();

            if (!refreshed) {
                localStorage.removeItem("token");
                return response;
            }

            config.headers.set(
                "Authorization",
                `Bearer ${localStorage.getItem("token")}`
            );
            return ApiClient(config);
        }

        return response;
    },
    (error) => Promise.reject(error)
);

export default ApiClient;
