import { UserManager, WebStorageStateStore } from "oidc-client-ts";

const oidcConfig = {

  authority: "https://eshwar-instance-d3tgbk.us1.zitadel.cloud/",

  client_id: "374945630113619179",

  redirect_uri: "http://localhost:3001/",

  post_logout_redirect_uri: "http://localhost:3001/",

  response_type: "code",

  scope: "openid profile email",

  userStore: new WebStorageStateStore({
    store: window.localStorage
  }),

  loadUserInfo: true
};

const userManager = new UserManager(oidcConfig);

export default userManager;