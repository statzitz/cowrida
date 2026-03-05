with import
  (builtins.fetchTarball "https://github.com/NixOS/nixpkgs/archive/dd9b079222d43e1943b6ebd802f04fd959dc8e61.tar.gz")
  { };
let
  python = python3;
in
mkShell {
  packages = with python.pkgs; [
    # tools
    python
    ruff

    # python libs
    paramiko
    docker
  ];
}
