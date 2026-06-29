{
  description = "Python development environment using uv";

  inputs = {
    nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";
  };

  outputs = { self, nixpkgs }:
    let
      # サポートするアーキテクチャのリスト
      allSystems = [ "x86_64-linux" "aarch64-linux" "x86_64-darwin" "aarch64-darwin" ];
      forAllSystems = nixpkgs.lib.genAttrs allSystems;
    in
    {
      devShells = forAllSystems (system:
        let
          pkgs = import nixpkgs { inherit system; };
        in
        {
          default = pkgs.mkShell {
            packages = with pkgs; [
              python311 # 必要に応じてバージョンを変更 (例: python310, python312)
              uv
            ];

            shellHook = ''
              echo "🚀 Nix devshell for Python loaded!"
              echo "Python version: $(python --version)"
              echo "uv version: $(uv --version)"

              # 仮想環境(.venv)が存在しない場合はuvで爆速作成
              if [ ! -d .venv ]; then
                echo "Creating virtual environment with uv..."
                uv venv
              fi

              # 仮想環境のアクティベート
              source .venv/bin/activate
            '';
          };
        });
    };
}
