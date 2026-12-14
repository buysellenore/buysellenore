/*
  Team storage for "Add a standard" (optional).

  Leave this as null and every visitor's standards stay in their own browser.

  To share standards live across your company, create a Supabase project (see SETUP.md),
  then replace null with your project's URL and its anon/publishable key, for example:

  window.CCF_TEAM_STORAGE = {
    supabaseUrl: "https://abcd1234.supabase.co",
    supabaseKey: "sb_publishable_xxxxxxxxxxxxxxxx",
    companyName: "Acme Ltd"
  };

  The anon/publishable key is meant to be public: access is controlled by the
  sign-in and the database policies in SETUP.md, not by keeping this key secret.
*/
window.CCF_TEAM_STORAGE = null;
