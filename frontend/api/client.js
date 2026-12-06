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

const refreshState = { request: undefined };

ApiClient.interceptors.response.use(
    async (response) => {
        const { config, status } = response;
        const authorization = config.headers?.get?.("Authorization");

        if (
            status !== 401 ||
            !authorization ||
            config._retry ||
            config.skipAuthRefresh
        ) {
            return response;
        }

        config._retry = true;
        if (refreshState.request === undefined) {
            refreshState.request = (async () => {
                try {
                    return await ApiClient.post(
                        "user/update-token",
                        undefined,
                        { skipAuthRefresh: true }
                    );
                } finally {
                    refreshState.request = undefined;
                }
            })();
        }

        const refreshResponse = await refreshState.request;
        if (refreshResponse.status !== 200) {
            localStorage.removeItem("token");
            config.headers.delete("Authorization");
            return ApiClient(config);
        }

        localStorage.setItem("token", refreshResponse.data.access_token);
        config.headers.set(
            "Authorization",
            `Bearer ${refreshResponse.data.access_token}`
        );
        return ApiClient(config);
    },
    (error) => {
        return Promise.reject(error);
    }
);

export default ApiClient;
