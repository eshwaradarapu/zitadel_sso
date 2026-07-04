import { UserManager, WebStorageStateStore } from "oidc-client-ts";

const oidcConfig = {

  authority: "https://eshwar-instance-d3tgbk.us1.zitadel.cloud/",

  client_id: "374899020994349443",

  redirect_uri: "http://localhost:3000/",

  post_logout_redirect_uri: "http://localhost:3000/",

  response_type: "code",

  scope: "openid profile email",

  userStore: new WebStorageStateStore({
    store: window.localStorage
  }),

  loadUserInfo: true
};

export const userManager = new UserManager(oidcConfig);