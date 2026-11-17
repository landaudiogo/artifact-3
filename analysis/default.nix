{ pkgs ? import <nixpkgs> {} }:
pkgs.mkShell {
    packages = with pkgs; [ 
        (python3.withPackages (py-pkgs: with py-pkgs; [
            marimo
            clickhouse-connect
            pandas
            sqlglot
            duckdb
            altair
        ]))
    ];
}
