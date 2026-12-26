# Upload to the existing repository

Destination: https://github.com/Armin-hamidi/post-quantum-cryptography-NIST-research

The archive contains a single folder called `post-quantum-cryptography-NIST-research`. Extract it. Do not upload the ZIP itself or nest the folder in the repository.

## Recommended: Git (all files, including hidden workflow files)

1. Open a terminal in a directory **outside** the extracted project. Clone into a separate directory:

   ```sh
   git clone https://github.com/Armin-hamidi/post-quantum-cryptography-NIST-research.git pqc-repo
   ```

2. In your file manager, open the extracted project folder. Copy **its contents** into `pqc-repo`. Enable hidden files (`.github`, `.gitignore`). Replace the old README if you want the new one. Do not replace or delete `pqc-repo/.git`. Keep any existing files you want to retain.
3. Open a terminal in `pqc-repo` and run:

   ```sh
   git status
   git add .
   git diff --cached --stat
   git commit -m "Add NIST PQC research report, reproducible labs and reference data"
   git push origin main
   ```

   If Git asks for identity, use `git config user.name "Your Name"` and `git config user.email "your-email@example.com"` in the clone. Authenticate through Git Credential Manager, GitHub CLI, or SSH; never paste credentials into source code. If your default branch differs, use `git branch --show-current` and push that branch. If rejected because the remote advanced, fetch and integrate the remote changes; never force push just to bypass this.
4. Open the GitHub repository. Check that README.md, docs/research-report.pdf, data/, src/, tests/, results/ and .github/workflows/checks.yml appear at the root. Click the PDF link, then check the Actions tab.

## Browser-only option

Open your repository, select Add file > Upload files and drag the **contents** of the extracted folder into the upload area (not the enclosing folder or ZIP). Review the files and commit. Hidden files can be missed by browser upload, so use Git for the workflow and `.gitignore` or create those separately using Add file > Create new file with their complete paths.

Suggested repository description: NIST post-quantum cryptography research, critical literature review, reproducible OpenSSL benchmarks and migration labs.

Suggested topics: post-quantum-cryptography, nist, ml-kem, ml-dsa, slh-dsa, cybersecurity, cryptography, openssl, research.

Before publication: read the report, rerun at least the quick lab, verify the source access notes, and decide whether to add a license. No license was selected on your behalf.
