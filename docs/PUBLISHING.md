# Publishing to GitHub

Create a new public repository named `opencommerce-ai` on your own GitHub account. Do not initialize it with another README, license or gitignore if you plan to push from your local folder.

Unzip this release and open a terminal inside the extracted `opencommerce-ai` directory. Install Git if needed and ensure Git is configured with your own name and email.

```sh
git init -b main
git add .
git commit -m "Initial release of OpenCommerce AI"
git remote add origin https://github.com/YOUR-USERNAME/opencommerce-ai.git
git push -u origin main
```

Sign in to GitHub when your Git credential manager requests it. Alternatively, create the repository in a browser and use GitHub Desktop to publish the extracted directory, or use GitHub's file upload interface with the extracted source tree (not the ZIP file).

Check that the README, MIT license, source folders, hidden .github workflow folder, tests and docs are visible. Check Actions for test results. Share the real repository link when applying to a program. Do not claim download counts, users or external contributions without evidence.
