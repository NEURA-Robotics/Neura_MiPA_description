<p align="center">
  <img src="MiPA_Gen3.png" alt="MiPA" width="40%">
</p>

<h1 align="center">Neura MiPA description</h1>

<p align="center">
  <a href="https://opensource.org/licenses/Apache-2.0">
    <img src="https://img.shields.io/badge/License-Apache_2.0-pink.svg" alt="License">
  </a>
</p>

URDF files for Neura's [MiPA robot][1].

[1]: https://neura-robotics.com/products/mipa/
## Tests

The URDFs are checked on every pull request (`.github/workflows/test.yml`).
To run the checks locally:

```bash
sudo apt install liburdfdom-tools   # provides check_urdf
pip install -r tests/requirements.txt
pytest tests
```

After changing a `.xacro` file, regenerate the URDFs with
`./scripts/generate_urdfs.sh` and commit them together.
