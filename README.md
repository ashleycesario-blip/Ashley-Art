# Ashley Art

This repo gives Claude a skill called **banana**, which makes and edits images with Google's Gemini image models. It includes a **prf-studio** preset, so images start from the PRF Studio look.

## One step left: add your Google AI key

1. Go to [Google AI Studio](https://aistudio.google.com/apikey), sign in and create an API key. Turn on billing for it, because Google has no free tier for these image models.
2. In Claude Code on the web, open the settings of the cloud environment you use with this repo.
3. Add an environment variable named `GOOGLE_AI_API_KEY`, paste the key as its value, and save.
4. Start a new session. Sessions that were already open won't see the key.

Don't paste the key into a chat or save it in a file in this repo. Anyone who can use that cloud environment can use the key.

To check the setup, ask Claude to "run the banana setup check". It confirms that the key is there, but only making an image proves that Google accepts it.

## Using it

Ask in plain words, for example:

- "Use banana with the prf-studio preset to make a travertine entry hall with a green onyx console."
- "Use banana to edit this photo: remove the cords, change nothing else."

An image costs about $0.10 at the default size ([Google's prices](https://ai.google.dev/gemini-api/docs/pricing)). In a cloud session, ask Claude to give you the image file before you finish, because files left there are eventually deleted.

## Changing the look

The preset is [`prf-studio.json`](.claude/skills/banana/presets/prf-studio.json). It sets the colors, materials, light, mood and the 4:5 Instagram shape. Ask Claude to change it, or to add another preset, and to commit the change so that it lasts.
