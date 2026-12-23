{
  description = "Scenes for the case lights, through OpenRGB";
  inputs.nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";
  outputs = { nixpkgs, ... }:
    let pkgs = nixpkgs.legacyPackages.x86_64-linux;
    in {
      # Python with the OpenRGB client: nix build .#python -o .python
      packages.x86_64-linux.python = pkgs.python3.withPackages (p: [ p.openrgb-python ]);
    };
}
