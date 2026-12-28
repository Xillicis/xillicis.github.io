# Xillicis’ blog

Copy this folder’s contents into the website root. Only the placeholder blog.html needs replacing. Keep the existing art folder and style.css. The prebuilt archive works immediately. Posts are ordered by their filename dates.

## Write a post

Save a UTF-8 file such as posts/2026-12-28-christmas-hack.md with the following structure.

    # Developing my Christmas ROM hack

    My first paragraph.

    ## Overworld snow

    A second paragraph with **bold text** and [a link](https://example.org).

    ![Snowfall in town](images/snow.png)

Put that image in blog/images/snow.png. The image path is relative to the rendered article. Use lowercase letters, digits and hyphens for the filename slug. Keep private drafts outside the repository. All committed files are public. Only build Markdown you trust, since raw HTML is enabled for captions.

## Build

On Linux Mint, install Pandoc once with `sudo apt install pandoc`. Python 3.8 or later is required. No pip packages needed.

    python3 build_blog.py
    python3 -m http.server 8000 --bind 127.0.0.1

Open http://localhost:8000/blog.html and check the links. Stop the server with Ctrl+C. Commit the Markdown, script, CSS, images and generated HTML together. Edit posts in posts/, not the generated HTML. When renaming or removing a post, remove its obsolete HTML file manually.

The original Blogspot address and timestamp are preserved in a comment after each imported title. Keep that comment when editing. Existing comments, followers, widgets and Blogger theme remain on Blogspot.
