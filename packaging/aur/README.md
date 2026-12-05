# AUR packaging

Two packages live here:

| Directory | Package | Source |
|---|---|---|
| `mycelium-term/` | `mycelium-term` | release sdist attached to the GitHub release |
| `mycelium-term-git/` | `mycelium-term-git` | latest `main` branch |

The AUR already has a different project called `mycelium`, so the package name
is `mycelium-term`.

## Install from AUR

Once the package is published:

```bash
yay -S mycelium-term
# or the rolling package
yay -S mycelium-term-git
```

## Install from this checkout, before publishing

`yay` can build a local PKGBUILD directory:

```bash
git clone https://github.com/trimming-sudo/mycelium.git
cd mycelium
yay -Bi packaging/aur/mycelium-term-git
```

That installs `/usr/bin/mycelium` and the Python module into the system
site-packages. Remove it with `yay -Rns mycelium-term-git`.

## Publish or update

The AUR only accepts pushes over SSH. One-time setup:

```bash
ssh-keygen -t ed25519 -C "aur" -f ~/.ssh/aur
cat ~/.ssh/aur.pub
```

Add the public key to your AUR account, then:

```bash
git clone ssh://aur@aur.archlinux.org/mycelium-term.git
cd mycelium-term
cp /path/to/mycelium/packaging/aur/mycelium-term/PKGBUILD .
makepkg --printsrcinfo > .SRCINFO
git add PKGBUILD .SRCINFO
git commit -m "mycelium-term 2.5.0"
git push
```

Repeat the same steps in a second checkout for `mycelium-term-git`.

### Release hash

The stable `PKGBUILD` points at:

```
https://github.com/trimming-sudo/mycelium/releases/download/v2.5.0/mycelium_term-2.5.0.tar.gz
```

After the release asset is uploaded, compute its hash and put it in
`sha256sums`:

```bash
curl -L -o mycelium_term-2.5.0.tar.gz \
  https://github.com/trimming-sudo/mycelium/releases/download/v2.5.0/mycelium_term-2.5.0.tar.gz
sha256sum mycelium_term-2.5.0.tar.gz
```

Then regenerate `.SRCINFO`:

```bash
makepkg --printsrcinfo > .SRCINFO
```

## Validate locally

```bash
cd packaging/aur/mycelium-term
makepkg --printsrcinfo
cd ../mycelium-term-git
makepkg --printsrcinfo
```

A full `makepkg -si` needs the `python-build`, `python-installer` and
`python-wheel` packages from the Arch repositories.
