# Mirror of History - Open Source Edition

> 🚀 **Quick Start**: See main [README.md](README.md) file  
> 📖 **Detailed Documentation**: See [docs/](docs/) directory

## 🌟 Open Source Edition Features

This is the open source version of the Mirror of History project, designed specifically for researchers and developers:

### 🎯 Open Source Advantages
- **Fully Open Source**: MIT license, freely usable and modifiable
- **Open Data**: Complete sample datasets and pre-trained vectors provided
- **Comprehensive Documentation**: Detailed technical documentation and API specifications
- **Community Support**: Active open source community and contributors

### 🔧 Developer Friendly
- **Modular Design**: Clear code structure and API interfaces
- **Flexible Configuration**: Supports multiple deployment methods and parameter tuning
- **High Extensibility**: Easy to add new data sources and models
- **Complete Testing**: Includes comprehensive test cases and examples

## 🚀 Quick Start

### 5-Minute Experience
```bash
# 1. Clone the project
git clone https://github.com/your-org/mirror-of-history.git
cd mirror-of-history

# 2. Install dependencies
pip install -r requirements.txt

# 3. Verify environment
python -c "from google.cloud import bigquery; print('✅ Environment ready')"

# 4. Run example
python run_mirror.py --show-dates
```

### Detailed Installation
```bash
# 1. Configure Google Cloud
gcloud auth application-default login
gcloud config set project YOUR_PROJECT_ID

# 2. Create configuration files
cp config/database.yaml.template config/database.yaml
cp env.template .env
# Edit configuration files

# 3. Run complete example
python run_mirror.py --target-date 2023-02-20
```

## 🤝 Contributing Guide

### How to Contribute

1. **Fork the Project**
   ```bash
   # Fork the project to your account on GitHub
   ```

2. **Create Feature Branch**
   ```bash
   git checkout -b feature/your-feature-name
   ```

3. **Develop and Test**
   ```bash
   # Run tests
   python -m pytest tests/
   
   # Check code style
   flake8 src/
   ```

4. **Commit Changes**
   ```bash
   git commit -m "feat: add new feature"
   git push origin feature/your-feature-name
   ```

5. **Create Pull Request**
   - Create PR on GitHub
   - Describe your changes in detail
   - Ensure all tests pass

### Types of Contributions

- 🐛 **Bug Fixes**: Fix issues with existing functionality
- ✨ **New Features**: Add new feature capabilities
- 📚 **Documentation**: Improve documentation and examples
- 🧪 **Testing**: Add or improve test cases
- 🔧 **Tools**: Improve development tools and scripts

## 🏗️ Development Environment

### Local Development
```bash
# 1. Clone your fork
git clone https://github.com/YOUR_USERNAME/mirror-of-history.git
cd mirror-of-history

# 2. Add upstream repository
git remote add upstream https://github.com/original-org/mirror-of-history.git

# 3. Create development environment
conda create -n mirror-history-dev python=3.9
conda activate mirror-history-dev
pip install -r requirements.txt
pip install -r requirements-dev.txt  # Development dependencies

# 4. Run tests
python -m pytest tests/ -v
```

### Code Standards
- Use `black` for code formatting
- Use `flake8` for code checking
- Follow PEP 8 coding standards
- Add appropriate type annotations

## 📊 Project Status

### Current Version: v1.0.0
- ✅ Core functionality complete
- ✅ Documentation comprehensive
- ✅ Test coverage complete
- 🔄 Continuous improvement ongoing

### Roadmap
- [ ] Multi-language support
- [ ] More data source integrations
- [ ] Visualization interface
- [ ] Performance optimization

## 🆘 Getting Help

### Community Resources
- 📖 **Documentation**: [docs/](docs/) directory
- 🐛 **Issue Reports**: [GitHub Issues](https://github.com/your-org/mirror-of-history/issues)
- 💬 **Discussions**: [GitHub Discussions](https://github.com/your-org/mirror-of-history/discussions)
- 📧 **Email**: [Project Email](mailto:contact@example.com)

### Frequently Asked Questions
- See troubleshooting section in main [README.md](README.md)
- Check detailed configuration guide in [docs/setup.md](docs/setup.md)

## 📄 License

This project is licensed under [MIT License](LICENSE) - see license file for details

## ⚠️ Disclaimer

This project is intended for research and educational purposes only and does not constitute investment advice. Users assume full risk when using this system for investment decisions.

---

*Welcome to the Mirror of History open source community! Let's build better AI financial analysis tools together.*
