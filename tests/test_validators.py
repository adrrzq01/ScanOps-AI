import pytest
from backend.validators import validate_ip, validate_url, validate_path, validate_github_url, ValidationError


class TestIPValidation:
    """Test IP address validation"""
    
    def test_valid_ipv4(self):
        """Test valid IPv4 addresses"""
        assert validate_ip("127.0.0.1") == "127.0.0.1"
        assert validate_ip("192.168.1.1") == "192.168.1.1"
        assert validate_ip("8.8.8.8") == "8.8.8.8"
    
    def test_invalid_ipv4(self):
        """Test invalid IPv4 addresses"""
        with pytest.raises(ValidationError):
            validate_ip("256.256.256.256")  # Octet too large
        
        with pytest.raises(ValidationError):
            validate_ip("abc.def.ghi.jkl")  # Not numeric
        
        with pytest.raises(ValidationError):
            validate_ip("")  # Empty string
    
    def test_ip_none(self):
        """Test None input"""
        with pytest.raises(ValidationError):
            validate_ip(None)


class TestURLValidation:
    """Test URL validation"""
    
    def test_valid_urls(self):
        """Test valid URLs"""
        assert validate_url("http://example.com") == "http://example.com"
        assert validate_url("https://example.com/path") == "https://example.com/path"
        assert validate_url("https://test.com?param=value") == "https://test.com?param=value"
    
    def test_invalid_scheme(self):
        """Test invalid schemes"""
        with pytest.raises(ValidationError):
            validate_url("ftp://example.com")  # FTP not allowed
        
        with pytest.raises(ValidationError):
            validate_url("example.com")  # Missing scheme
    
    def test_url_length(self):
        """Test URL length limit"""
        long_url = "http://example.com/" + "a" * 2000
        with pytest.raises(ValidationError):
            validate_url(long_url)


class TestPathValidation:
    """Test file path validation"""
    
    def test_valid_paths(self):
        """Test valid paths"""
        assert validate_path("/home/user/projects") == "/home/user/projects"
        assert validate_path("./relative/path") == "./relative/path"
    
    def test_directory_traversal_prevention(self):
        """Test protection against directory traversal"""
        with pytest.raises(ValidationError):
            validate_path("/home/user/../../../etc/passwd")  # Contains ..
        
        with pytest.raises(ValidationError):
            validate_path("../../sensitive")  # Contains ..
    
    def test_dangerous_paths(self):
        """Test blocked sensitive system paths"""
        with pytest.raises(ValidationError):
            validate_path("/etc/shadow")
        
        with pytest.raises(ValidationError):
            validate_path("/root/.ssh")
    
    def test_path_length(self):
        """Test path length limit"""
        long_path = "/home/" + "a" * 1000
        with pytest.raises(ValidationError):
            validate_path(long_path)


class TestGitHubURLValidation:
    """Test GitHub URL validation"""
    
    def test_valid_github_urls(self):
        """Test valid GitHub URLs"""
        assert validate_github_url("https://github.com/user/repo") == "https://github.com/user/repo"
        assert validate_github_url("https://github.com/user/repo.git") == "https://github.com/user/repo.git"
    
    def test_invalid_github_urls(self):
        """Test invalid GitHub URLs"""
        with pytest.raises(ValidationError):
            validate_github_url("https://gitlab.com/user/repo")  # Not GitHub
        
        with pytest.raises(ValidationError):
            validate_github_url("http://github.com/user/repo")  # HTTP not HTTPS
        
        with pytest.raises(ValidationError):
            validate_github_url("https://github.com/invalid")  # Missing repo
